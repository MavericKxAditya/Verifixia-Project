# ────────────────────────────────────────────────
#   Add this import at the top of the file
# ────────────────────────────────────────────────
from sklearn.metrics import confusion_matrix
import seaborn as sns
import matplotlib.pyplot as plt

# ────────────────────────────────────────────────
#   Add this block right after calculating accuracy/precision/recall/f1
# ────────────────────────────────────────────────

# Confusion Matrix
cm = confusion_matrix(all_labels, all_preds)

print("\n" + "="*60)
print("CONFUSION MATRIX")
print("     Predicted")
print("           Real    Fake")
print("-"*40)
print(f"Actual Real  | {cm[0,0]:4d}  | {cm[0,1]:4d}  |")
print(f"      Fake  | {cm[1,0]:4d}  | {cm[1,1]:4d}  |")
print("="*60)

# Optional: nice seaborn visualization (uncomment if you want the plot)
"""
plt.figure(figsize=(5,4))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=['Real', 'Fake'],
            yticklabels=['Real', 'Fake'])
plt.xlabel('Predicted')
plt.ylabel('Actual')
plt.title('Confusion Matrix')
plt.tight_layout()
plt.savefig('confusion_matrix.png', dpi=150)
plt.show()
print("Confusion matrix plot saved as 'confusion_matrix.png'")
"""