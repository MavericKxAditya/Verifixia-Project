import { useState, useEffect, useCallback, useRef } from "react";
import { Clock, Gauge, ScanFace } from "lucide-react";
import { toast } from "sonner";

import { VideoFeed } from "@/components/dashboard/VideoFeed";
import { ConfidenceGauge } from "@/components/dashboard/ConfidenceGauge";
import { DetectionLog, LogEntry } from "@/components/dashboard/DetectionLog";
import { SecurityScore } from "@/components/dashboard/SecurityScore";
import { MetricCard } from "@/components/dashboard/MetricCard";
import { ControlPanel } from "@/components/dashboard/ControlPanel";
import { AnalysisSummary } from "@/components/dashboard/AnalysisSummary";
import { ModelInfo } from "@/components/dashboard/ModelInfo";
import { uploadImage, fetchDetectionLogs, logLiveEvent } from "../../api";

export const Dashboard = () => {
  const [isMonitoring, setIsMonitoring] = useState(false);
  const [sensitivity, setSensitivity] = useState(65);
  const [confidenceScore, setConfidenceScore] = useState(0);
  const [securityScore, setSecurityScore] = useState(87);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [latency, setLatency] = useState(42);
  const [fps, setFps] = useState(30);
  const [facesScanned, setFacesScanned] = useState(1247);
  const [threatLevel, setThreatLevel] = useState<"safe" | "warning" | "danger">("safe");
  const [lastPrediction, setLastPrediction] = useState<"Real" | "Fake" | "Unknown">("Unknown");
  const [lastConfidence, setLastConfidence] = useState<number | null>(null);
  const [lastFilename, setLastFilename] = useState<string | undefined>(undefined);
  const [lastIsVideo, setLastIsVideo] = useState<boolean | undefined>(undefined);
  const [lastThreatLevel, setLastThreatLevel] = useState<string | undefined>(undefined);
  const [lastModelUsed, setLastModelUsed] = useState<string | undefined>(undefined);
  const [lastAnalysis, setLastAnalysis] = useState<Record<string, string> | undefined>(undefined);
  const [lastModelInfo, setLastModelInfo] = useState<Record<string, string> | undefined>(undefined);
  const [lastProcessingTime, setLastProcessingTime] = useState<Record<string, number> | undefined>(undefined);
  const [mediaSrc, setMediaSrc] = useState<string | null>(null);
  const [mediaType, setMediaType] = useState<"image" | "video" | null>(null);
  const [currentObjectUrl, setCurrentObjectUrl] = useState<string | null>(null);
  const [liveSessionId, setLiveSessionId] = useState<string>(() => crypto.randomUUID());
  const previousThreatLevel = useRef<"safe" | "warning" | "danger">("safe");

  const addLogEntry = useCallback((entry: Omit<LogEntry, "id" | "timestamp">) => {
    const now = new Date();
    const timestamp = now.toLocaleTimeString("en-US", {
      hour12: false,
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    }) + "." + now.getMilliseconds().toString().padStart(3, "0");

    const newEntry: LogEntry = {
      id: crypto.randomUUID(),
      timestamp,
      ...entry,
    };

    setLogs((prev) => [newEntry, ...prev].slice(0, 50));
  }, []);

  const clearCurrentObjectUrl = useCallback(() => {
    if (!currentObjectUrl) return;
    URL.revokeObjectURL(currentObjectUrl);
    setCurrentObjectUrl(null);
  }, [currentObjectUrl]);

  const clearUploadedMedia = useCallback(() => {
    clearCurrentObjectUrl();
    setMediaSrc(null);
    setMediaType(null);
    setLastFilename(undefined);
    setLastIsVideo(undefined);
    setLastThreatLevel(undefined);
    setLastPrediction("Unknown");
    setLastConfidence(null);
    setLastModelUsed(undefined);
    setLastAnalysis(undefined);
    setLastModelInfo(undefined);
    setLastProcessingTime(undefined);
  }, [clearCurrentObjectUrl]);

  const hydratePersistedLogs = useCallback(async () => {
    try {
      const data = await fetchDetectionLogs();
      const serverLogs = Array.isArray(data?.items) ? data.items : [];
      const mappedLogs: LogEntry[] = serverLogs
        .slice()
        .reverse()
        .map((log: { timestamp?: string; filename?: string; prediction?: string }) => {
          const parsedTs = new Date(log.timestamp);
          const timestamp = Number.isNaN(parsedTs.getTime())
            ? String(log.timestamp ?? "")
            : parsedTs.toLocaleTimeString("en-US", {
                hour12: false,
                hour: "2-digit",
                minute: "2-digit",
                second: "2-digit",
              });

          const prediction = String(log.prediction || "Unknown");
          const message = `${log.filename || "Uploaded media"}: ${prediction}`;
          const type: LogEntry["type"] =
            prediction.toLowerCase() === "fake"
              ? "error"
              : prediction.toLowerCase() === "real"
              ? "success"
              : "info";

          return {
            id: crypto.randomUUID(),
            timestamp,
            message,
            type,
          };
        });

      setLogs((prev) => {
        const combined = [...prev, ...mappedLogs];
        const seen = new Set<string>();
        const deduped = combined.filter((entry) => {
          const key = `${entry.timestamp}|${entry.message}|${entry.type}`;
          if (seen.has(key)) return false;
          seen.add(key);
          return true;
        });
        return deduped.slice(0, 50);
      });
    } catch (error) {
      console.warn("Could not fetch persisted detection logs", error);
    }
  }, []);

  // Real-time frame capture for live monitoring
  useEffect(() => {
    if (!isMonitoring || !!mediaSrc) {
      setThreatLevel("safe");
      return;
    }

    let captureInterval: NodeJS.Timeout | null = null;
    let frameCount = 0;

    const captureFrame = async () => {
      console.log('Starting frame capture...');
      try {
        // Find the video element more specifically
        const video = document.querySelector('[data-testid="webcam-video"]') as HTMLVideoElement ||
                     document.querySelector('.absolute.inset-0.w-full.h-full.object-cover') as HTMLVideoElement ||
                     document.querySelector('video') as HTMLVideoElement;

        if (!video || !video.videoWidth || !video.videoHeight) {
          console.log('Video element not ready:', { video: !!video, width: video?.videoWidth, height: video?.videoHeight, readyState: video?.readyState, paused: video?.paused });
          return;
        }

        // Ensure video is actually playing
        if (video.paused || video.readyState < 2) {
          console.log('Video not playing or not ready');
          return;
        }

        // Create a canvas to capture the current frame
        const canvas = document.createElement('canvas');
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        const ctx = canvas.getContext('2d');

        if (!ctx) {
          console.error('Could not get canvas context');
          return;
        }

        // Draw the current video frame to canvas
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

        // Convert canvas to blob
        canvas.toBlob(async (blob) => {
          if (!blob) {
            console.error('Could not create blob from canvas');
            return;
          }

          // Create a File object from the blob
          const file = new File([blob], `frame_${frameCount++}.jpg`, { type: 'image/jpeg' });

          try {
            // Send frame to backend for analysis
            console.log('Sending frame to backend for analysis...');
            const result = await uploadImage(file);

            console.log('Frame analysis result:', result);

            // Update UI with real prediction results
            const prediction = result.prediction?.toLowerCase();
            const confidence = result.confidence || 0;

            setLastPrediction(prediction === 'fake' ? 'Fake' : prediction === 'real' ? 'Real' : 'Unknown');
            setLastConfidence(confidence);
            setConfidenceScore(confidence);

            // Update latency with real processing time
            if (result.processing_time?.total_ms) {
              setLatency(Math.round(result.processing_time.total_ms));
            }

            // Log the live event
            await logLiveEvent({
              prediction: result.prediction,
              confidence: result.confidence,
              source_type: 'live',
              filename: file.name,
              threat_level: result.threat_level,
              model_used: result.model_used,
              processing_time_ms: result.processing_time?.total_ms || 0
            });

            // Add log entry
            addLogEntry({
              message: `Live frame analysis: ${result.prediction} (${confidence.toFixed(1)}% confidence)`,
              type: prediction === 'fake' ? 'error' : prediction === 'real' ? 'success' : 'info'
            });

          } catch (error) {
            console.error('Frame analysis failed:', error);
            // Fallback to safe state on error
            setThreatLevel("safe");
          }
        }, 'image/jpeg', 0.8); // 80% quality

      } catch (error) {
        console.error('Frame capture failed:', error);
      }
    };

    // Capture frames every 3 seconds (increased from 2)
    captureInterval = setInterval(captureFrame, 3000);

    // Initial capture after 3 seconds (increased from 1)
    setTimeout(captureFrame, 3000);

    return () => {
      if (captureInterval) {
        clearInterval(captureInterval);
      }
    };
  }, [isMonitoring, mediaSrc, addLogEntry]);

  // Update metrics based on real processing times
  useEffect(() => {
    if (!isMonitoring || !!mediaSrc) return;

    const metricInterval = setInterval(() => {
      // Update FPS (simulate 2 FPS for frame capture rate)
      setFps(2);

      // Update faces scanned
      setFacesScanned((prev) => prev + 1);

      // Latency will be updated from actual processing times in the frame capture effect
    }, 500);

    return () => clearInterval(metricInterval);
  }, [isMonitoring, mediaSrc]);

  // Trigger alert toast when deepfake detected
  useEffect(() => {
    if (threatLevel === "danger" && isMonitoring) {
      toast.error("⚠️ DEEPFAKE DETECTED", {
        description: "High probability of synthetic media manipulation detected in video feed.",
        duration: 5000,
        className: "cyber-glow-red",
      });
    }
  }, [threatLevel, isMonitoring]);

  useEffect(() => {
    hydratePersistedLogs();
  }, [hydratePersistedLogs]);

  useEffect(() => {
    return () => {
      if (currentObjectUrl) {
        URL.revokeObjectURL(currentObjectUrl);
      }
    };
  }, [currentObjectUrl]);

  const handleStartStop = () => {
    setIsMonitoring(!isMonitoring);
    if (!isMonitoring) {
      const nextSessionId = crypto.randomUUID();
      setLiveSessionId(nextSessionId);
      if (mediaSrc) {
        clearUploadedMedia();
        addLogEntry({ message: "Uploaded media removed. Switched to live monitoring feed.", type: "info" });
      }
      addLogEntry({ message: "Monitoring session started", type: "info" });
      logLiveEvent({
        session_id: nextSessionId,
        source: "Live Monitoring",
        event_name: "monitoring_started",
        prediction: "Unknown",
        threat_level: "low",
        latency_ms: latency,
      }).catch((err) => console.warn("Failed to persist live start event", err));
      toast.success("Monitoring Started", {
        description: "Verifixia is now analyzing the video feed.",
      });
    } else {
      addLogEntry({ message: "Monitoring session ended", type: "info" });
      logLiveEvent({
        session_id: liveSessionId,
        source: "Live Monitoring",
        event_name: "monitoring_stopped",
        prediction: lastPrediction,
        threat_level: threatLevel,
        confidence: lastConfidence ?? 0,
        latency_ms: latency,
      }).catch((err) => console.warn("Failed to persist live stop event", err));
      setConfidenceScore(0);
      toast.info("Monitoring Stopped", {
        description: "Video analysis has been paused.",
      });
    }
  };

  const handleUploadMedia = async (file: File) => {
    if (mediaSrc) {
      clearUploadedMedia();
    }

    addLogEntry({
      message: `Upload received: "${file.name}". Running deepfake analysis...`,
      type: "info",
    });

    try {
      const result = await uploadImage(file);

      const prediction =
        result?.prediction ??
        (result?.isFake === true ? "Fake" : result?.isFake === false ? "Real" : "Unknown");

      const rawConfidence = typeof result?.confidence === "string"
        ? parseFloat(result.confidence)
        : result?.confidence;

      if (typeof rawConfidence === "number" && !Number.isNaN(rawConfidence)) {
        const percentScore = rawConfidence <= 1 ? rawConfidence * 100 : rawConfidence;
        setConfidenceScore(Math.round(Math.min(100, Math.max(0, percentScore))));
        setLastConfidence(percentScore);
      }

      setLastPrediction(prediction as "Real" | "Fake" | "Unknown");
      setLastFilename(result?.filename ?? file.name);
      setLastIsVideo(result?.isVideo === true);
      setLastThreatLevel(result?.threat_level);
      setLastModelUsed(result?.model_used);
      setLastAnalysis(result?.analysis);
      setLastModelInfo(result?.model_info);
      setLastProcessingTime(result?.processing_time);

      if (result?.file_url) {
        clearCurrentObjectUrl();
        setMediaSrc(result.file_url);
        setMediaType(result.isVideo ? "video" : "image");
      } else {
        const localUrl = URL.createObjectURL(file);
        setCurrentObjectUrl(localUrl);
        setMediaSrc(localUrl);
        setMediaType(result?.isVideo ? "video" : "image");
      }

      // Add detailed log entry
      const logMessage = result?.model_used 
        ? `Analysis complete using ${result.model_used}: ${prediction} (${Math.round(rawConfidence || 0)}%)`
        : `Analysis complete for "${file.name}": ${prediction}`;

      addLogEntry({
        message: logMessage,
        type: prediction === "Fake" ? "error" : prediction === "Real" ? "success" : "info",
      });

      // Show detailed toast
      const toastDescription = result?.processing_time?.total_ms
        ? `Confidence: ${Math.round(rawConfidence || 0)}% | Processing: ${result.processing_time.total_ms.toFixed(1)}ms`
        : typeof rawConfidence === "number"
        ? `Confidence: ${Math.round(rawConfidence)}%`
        : "Confidence score not available.";

      toast.success(`Media analysis complete (${prediction})`, {
        description: toastDescription,
      });

      // Pull persisted logs so upload history survives refresh and appears in forensic views.
      hydratePersistedLogs();
    } catch (error) {
      console.error("Upload failed", error);
      addLogEntry({
        message: `Analysis failed for "${file.name}". Please try again.`,
        type: "error",
      });
      toast.error("Media analysis failed", {
        description: "Could not analyze the uploaded file. Please try again.",
      });
    }
  };

  useEffect(() => {
    const threatRaised = previousThreatLevel.current !== "danger" && threatLevel === "danger";
    previousThreatLevel.current = threatLevel;
    if (!isMonitoring || !threatRaised) return;

    logLiveEvent({
      session_id: liveSessionId,
      source: "Live Monitoring",
      event_name: "deepfake_alert",
      prediction: "Fake",
      threat_level: "high",
      confidence: confidenceScore,
      latency_ms: latency,
      message: "High probability synthetic manipulation detected in live feed.",
    }).catch((err) => console.warn("Failed to persist live alert event", err));
  }, [threatLevel, isMonitoring, liveSessionId, confidenceScore, latency]);

  const handleClearMedia = () => {
    if (!mediaSrc) return;
    clearUploadedMedia();
    addLogEntry({ message: "Uploaded media removed by user.", type: "info" });
    toast.info("Media removed", {
      description: "You can upload another file or continue with live monitoring.",
    });
  };

  return (
    <div className="max-w-[1600px] mx-auto space-y-4 md:space-y-6">
      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 md:gap-6">
        {/* Left Column - Video Feed & Gauge */}
        <div className="lg:col-span-2 space-y-4 md:space-y-6">
          <VideoFeed isMonitoring={isMonitoring} threatLevel={threatLevel} mediaSrc={mediaSrc} mediaType={mediaType} />
          <ConfidenceGauge value={confidenceScore} isMonitoring={isMonitoring} />
        </div>

        {/* Right Column - Sidebar */}
        <div className="space-y-4 md:space-y-6">
          <SecurityScore score={securityScore} trend="up" />
          <ControlPanel
            isMonitoring={isMonitoring}
            sensitivity={sensitivity}
            onStartStop={handleStartStop}
            onSensitivityChange={setSensitivity}
            onUploadMedia={handleUploadMedia}
            hasUploadedMedia={Boolean(mediaSrc)}
            onClearMedia={handleClearMedia}
          />
          <ModelInfo
            modelData={lastModelInfo}
            processingTime={lastProcessingTime}
            isLoaded={!!lastModelUsed}
          />
          <AnalysisSummary
            prediction={lastPrediction}
            confidence={lastConfidence}
            filename={lastFilename}
            isVideo={lastIsVideo}
            threatLevel={lastThreatLevel}
            modelUsed={lastModelUsed}
            analysis={lastAnalysis}
          />
          <div className="h-[300px]">
            <DetectionLog logs={logs} />
          </div>
        </div>
      </div>

      {/* Bottom Metrics Row */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <MetricCard
          title="Average Latency"
          value={latency}
          unit="ms"
          icon={Clock}
          trend={{ value: 12, isPositive: true }}
        />
        <MetricCard
          title="Frame Analysis Rate"
          value={fps}
          unit="FPS"
          icon={Gauge}
          trend={{ value: 5, isPositive: true }}
        />
        <MetricCard
          title="Total Faces Scanned"
          value={facesScanned.toLocaleString()}
          icon={ScanFace}
        />
      </div>
    </div>
  );
};

export default Dashboard;
