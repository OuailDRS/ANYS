// Annys - Audio utilities
export class AudioRecorder {
  private mediaRecorder: MediaRecorder | null = null;
  private chunks: Blob[] = [];
  private stream: MediaStream | null = null;

  async start(): Promise<void> {
    this.chunks = [];
    this.stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    this.mediaRecorder = new MediaRecorder(this.stream, {
      mimeType: MediaRecorder.isTypeSupported("audio/webm") ? "audio/webm" : "audio/mp4",
    });
    this.mediaRecorder.ondataavailable = (e) => {
      if (e.data.size > 0) this.chunks.push(e.data);
    };
    this.mediaRecorder.start();
  }

  stop(): Promise<Blob> {
    return new Promise((resolve) => {
      if (!this.mediaRecorder) { resolve(new Blob()); return; }
      this.mediaRecorder.onstop = () => {
        const blob = new Blob(this.chunks, { type: this.mediaRecorder?.mimeType || "audio/webm" });
        this.chunks = [];
        if (this.stream) { this.stream.getTracks().forEach(t => t.stop()); this.stream = null; }
        resolve(blob);
      };
      this.mediaRecorder.stop();
    });
  }

  isRecording(): boolean { return this.mediaRecorder?.state === "recording"; }
}

export function playAudioBase64(base64: string): HTMLAudioElement {
  const audioSrc = "data:audio/wav;base64," + base64;
  const audio = new Audio(audioSrc);
  audio.play().catch(console.error);
  return audio;
}
