#!/usr/bin/env python3
"""
Test script to evaluate model accuracy on the Verifixia dataset.
Uploads test images and records predictions.
"""

import requests
import os
import json
import time
from pathlib import Path

# Backend URL
BACKEND_URL = "http://localhost:3001"

def test_image(image_path, expected_label):
    """Upload an image and get prediction"""
    try:
        with open(image_path, 'rb') as f:
            files = {'image': f}
            response = requests.post(f"{BACKEND_URL}/api/upload", files=files)

        if response.status_code == 200:
            result = response.json()
            prediction = result.get('prediction', '').lower()
            confidence = result.get('confidence', 0)

            # Determine if prediction matches expected
            is_correct = False
            if expected_label == 'fake' and prediction == 'fake':
                is_correct = True
            elif expected_label == 'real' and prediction == 'real':
                is_correct = True

            return {
                'filename': os.path.basename(image_path),
                'expected': expected_label,
                'prediction': prediction,
                'confidence': confidence,
                'correct': is_correct,
                'success': True
            }
        else:
            return {
                'filename': os.path.basename(image_path),
                'expected': expected_label,
                'error': f"HTTP {response.status_code}",
                'success': False
            }
    except Exception as e:
        return {
            'filename': os.path.basename(image_path),
            'expected': expected_label,
            'error': str(e),
            'success': False
        }

def main():
    # Test directories
    fake_dir = Path("../DATA/Fake")
    real_dir = Path("../DATA/Real")

    results = []
    total_tests = 0
    correct_predictions = 0

    print("Starting accuracy test...")
    print(f"Testing {min(50, len(list(fake_dir.glob('*.jpg'))))} fake images and {min(50, len(list(real_dir.glob('*.jpg'))))} real images")

    # Test fake images
    fake_images = list(fake_dir.glob('*.jpg'))[:50]  # Test first 50
    for img_path in fake_images:
        result = test_image(str(img_path), 'fake')
        results.append(result)
        total_tests += 1
        if result.get('correct', False):
            correct_predictions += 1
        print(f"Fake: {result['filename']} -> {result.get('prediction', 'error')} (conf: {result.get('confidence', 0):.1f}%) {'PASS' if result.get('correct', False) else 'FAIL'}")
        time.sleep(0.1)  # Small delay to avoid overwhelming the server

    # Test real images
    real_images = list(real_dir.glob('*.jpg'))[:50]  # Test first 50
    for img_path in real_images:
        result = test_image(str(img_path), 'real')
        results.append(result)
        total_tests += 1
        if result.get('correct', False):
            correct_predictions += 1
        print(f"Real: {result['filename']} -> {result.get('prediction', 'error')} (conf: {result.get('confidence', 0):.1f}%) {'PASS' if result.get('correct', False) else 'FAIL'}")
        time.sleep(0.1)

    # Calculate accuracy
    accuracy = (correct_predictions / total_tests * 100) if total_tests > 0 else 0

    # Save results
    with open('accuracy_test_results.json', 'w') as f:
        json.dump({
            'total_tests': total_tests,
            'correct_predictions': correct_predictions,
            'accuracy': round(accuracy, 2),
            'results': results
        }, f, indent=2)

    print("\nTest completed!")
    print(f"Accuracy: {correct_predictions}/{total_tests} = {accuracy:.2f}%")
    print("Results saved to accuracy_test_results.json")

if __name__ == "__main__":
    main()