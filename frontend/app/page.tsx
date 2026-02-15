"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";

type Status = "idle" | "processing" | "done" | "error";
type UploadStatus = "idle" | "uploading" | "uploaded" | "error";

const StatusDot = ({ status }: { status: Status }) => {
  if (status === "idle") return null;
  const colors: Record<string, string> = {
    processing: "bg-foreground animate-pulse-dot",
    done: "bg-success",
    error: "bg-destructive",
  };
  return <span className={`inline-block w-1.5 h-1.5 ${colors[status]}`} />;
};

const SectionLabel = ({ children }: { children: React.ReactNode }) => (
  <h2 className="text-[10px] uppercase tracking-[0.25em] text-muted-foreground font-medium">
    {children}
  </h2>
);

const Home = () => {
  const [topic, setTopic] = useState("");
  const [status, setStatus] = useState<Status>("idle");
  const [videoUrl, setVideoUrl] = useState<string | null>(null);
  const [thumbnailUrl, setThumbnailUrl] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [uploadTitle, setUploadTitle] = useState("");
  const [uploadDescription, setUploadDescription] = useState("");
  const [uploadKeywords, setUploadKeywords] = useState("");
  const [privacyStatus, setPrivacyStatus] = useState<"public" | "private" | "unlisted">("private");
  const [category, setCategory] = useState("22");
  const [uploadStatus, setUploadStatus] = useState<UploadStatus>("idle");
  const [uploadMessage, setUploadMessage] = useState<string | null>(null);
  const [uploadError, setUploadError] = useState<string | null>(null);

  const BACKEND_BASE = process.env.NEXT_PUBLIC_BACKEND_URL || "";

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!topic.trim()) return;

    try {
      setStatus("processing");
      setError(null);

      const resp = await fetch(`${BACKEND_BASE}/generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ topic }),
      });

      const data = await resp.json();
      setVideoUrl(data.videoUrl);
      setThumbnailUrl(data.thumbnailUrl ?? null);
      setUploadTitle(data.title ?? "");
      setUploadDescription(data.description ?? "");
      setUploadKeywords(
        Array.isArray(data.keywords) ? data.keywords.join(", ") : data.keywords ?? ""
      );
      setStatus("done");
    } catch {
      setError("Something went wrong.");
      setStatus("error");
    }
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!videoUrl) return;

    try {
      setUploadStatus("uploading");
      setUploadError(null);

      const resp = await fetch(`${BACKEND_BASE}/upload`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          videoUrl,
          title: uploadTitle,
          description: uploadDescription,
          keywords: uploadKeywords,
          category,
          privacyStatus,
        }),
      });

      const data = await resp.json().catch(() => ({}));
      setUploadStatus("uploaded");
      setUploadMessage(data.videoId ? `Uploaded • ${data.videoId}` : "Uploaded");
    } catch {
      setUploadStatus("error");
      setUploadError("Upload failed.");
    }
  };

  return (
    <div className="min-h-screen bg-background text-foreground font-mono relative overflow-hidden">

      {/* Noise overlay */}
      <div className="fixed inset-0 z-[1] pointer-events-none opacity-[0.03]"
        style={{
          backgroundImage: `url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")`,
        }}
      />

      <div className="relative z-10 max-w-7xl mx-auto px-8 md:px-16 py-16 md:py-24">
        {/* Header */}
        <motion.header
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, ease: "easeOut" }}
          className="mb-20 md:mb-28"
        >
          <div className="flex items-center gap-3">
            <div className="w-2 h-2 bg-foreground" />
            <h1 className="text-3xl md:text-4xl font-semibold tracking-tight">
              Astronova
            </h1>
          </div>
          <p className="mt-3 ml-5 text-xs text-muted-foreground tracking-wide">
            AI Video Generation & Direct Publishing
          </p>
        </motion.header>

        {/* Main Grid */}
        <div className="grid grid-cols-1 md:grid-cols-12 gap-16 md:gap-20">
          {/* LEFT — Generate */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.15 }}
            className="md:col-span-5 space-y-10"
          >
            <div>
              <SectionLabel>Generate</SectionLabel>

              <form onSubmit={handleSubmit} className="mt-8 space-y-8">
                <div className="relative">
                  <input
                    type="text"
                    value={topic}
                    onChange={(e) => setTopic(e.target.value)}
                    placeholder="The life cycle of a star"
                    className="input-underline w-full py-3 text-base text-foreground placeholder:text-muted-foreground"
                  />
                  <div className="absolute right-0 top-1/2 -translate-y-1/2">
                    <StatusDot status={status} />
                  </div>
                </div>

                <button
                  type="submit"
                  disabled={status === "processing"}
                  className="bg-primary text-primary-foreground px-10 py-3 text-xs tracking-[0.15em] uppercase font-medium transition-opacity hover:opacity-75 disabled:opacity-30"
                >
                  {status === "processing" ? "Generating..." : "Generate"}
                </button>
              </form>

              {error && (
                <motion.p
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="mt-4 text-xs text-destructive"
                >
                  {error}
                </motion.p>
              )}
            </div>

            {/* Decorative lines */}
            <div className="hidden md:block space-y-3 pt-8">
              {[...Array(3)].map((_, i) => (
                <motion.div
                  key={i}
                  initial={{ scaleX: 0 }}
                  animate={{ scaleX: 1 }}
                  transition={{ duration: 0.8, delay: 0.5 + i * 0.1 }}
                  className="h-px bg-border origin-left"
                  style={{ width: `${70 - i * 20}%` }}
                />
              ))}
            </div>
          </motion.div>

          {/* RIGHT — Preview + Upload */}
          <AnimatePresence>
            {status === "done" && videoUrl && (
              <motion.div
                initial={{ opacity: 0, x: 40 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 40 }}
                transition={{ duration: 0.5, ease: "easeOut" }}
                className="md:col-span-7 space-y-16"
              >
                {/* Preview */}
                <div>
                  <SectionLabel>Preview</SectionLabel>

                  <div className="mt-6 space-y-4">
                    {thumbnailUrl && (
                      <motion.img
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        src={thumbnailUrl}
                        alt="Thumbnail"
                        className="w-full border border-border"
                      />
                    )}
                    <motion.video
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: 0.2 }}
                      src={videoUrl}
                      controls
                      className="w-full border border-border"
                    />
                  </div>
                </div>

                {/* Upload */}
                <div className="border-t border-border pt-12">
                  <SectionLabel>YouTube Upload</SectionLabel>

                  <form onSubmit={handleUpload} className="mt-8 space-y-6">
                    <input
                      type="text"
                      value={uploadTitle}
                      onChange={(e) => setUploadTitle(e.target.value)}
                      placeholder="Title"
                      className="input-underline w-full py-2 text-sm text-foreground placeholder:text-muted-foreground"
                    />
                    <textarea
                      value={uploadDescription}
                      onChange={(e) => setUploadDescription(e.target.value)}
                      placeholder="Description"
                      rows={3}
                      className="input-underline w-full py-2 text-sm text-foreground placeholder:text-muted-foreground resize-none"
                    />
                    <input
                      type="text"
                      value={uploadKeywords}
                      onChange={(e) => setUploadKeywords(e.target.value)}
                      placeholder="Keywords"
                      className="input-underline w-full py-2 text-sm text-foreground placeholder:text-muted-foreground"
                    />

                    <div className="flex gap-6 items-end">
                      <div className="space-y-1">
                        <label className="text-[10px] uppercase tracking-widest text-muted-foreground">
                          Privacy
                        </label>
                        <select
                          value={privacyStatus}
                          onChange={(e) => setPrivacyStatus(e.target.value as "public" | "private" | "unlisted")}
                          className="input-underline bg-background py-2 text-sm text-foreground cursor-pointer"
                        >
                          <option value="private">Private</option>
                          <option value="unlisted">Unlisted</option>
                          <option value="public">Public</option>
                        </select>
                      </div>

                      <div className="space-y-1">
                        <label className="text-[10px] uppercase tracking-widest text-muted-foreground">
                          Category
                        </label>
                        <input
                          type="text"
                          value={category}
                          onChange={(e) => setCategory(e.target.value)}
                          className="input-underline w-16 py-2 text-sm text-foreground"
                        />
                      </div>
                    </div>

                    <button
                      type="submit"
                      disabled={uploadStatus === "uploading"}
                      className="bg-primary text-primary-foreground px-10 py-3 text-xs tracking-[0.15em] uppercase font-medium transition-opacity hover:opacity-75 disabled:opacity-30"
                    >
                      {uploadStatus === "uploading" ? "Uploading..." : "Upload"}
                    </button>
                  </form>

                  {uploadMessage && (
                    <motion.p
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      className="mt-4 text-xs text-success"
                    >
                      {uploadMessage}
                    </motion.p>
                  )}
                  {uploadError && (
                    <motion.p
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      className="mt-4 text-xs text-destructive"
                    >
                      {uploadError}
                    </motion.p>
                  )}
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {/* Footer */}
        <motion.footer
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.8 }}
          className="mt-32 pt-8 border-t border-border"
        >
          <div className="flex items-center justify-between">
            <p className="text-[10px] text-muted-foreground tracking-wide">
              © 2026 Astronova
            </p>
            <div className="flex items-center gap-2">
              <span className="w-1 h-1 bg-muted-foreground" />
              <span className="text-[10px] text-muted-foreground tracking-wide">
                v1.0
              </span>
            </div>
          </div>
        </motion.footer>
      </div>
    </div>
  );
};

export default Home;
