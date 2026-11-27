import { useEffect, useRef, useState } from "react";
import { Mic, MicOff, Phone, PhoneOff, Radio, X } from "lucide-react";
import { PipecatClient, RTVIEvent } from "@pipecat-ai/client-js";
import { SmallWebRTCTransport } from "@pipecat-ai/small-webrtc-transport";

function VoiceCall({ onCallStateChange, onTranscript }) {
  const clientRef = useRef(null);
  const audioRef = useRef(null);

  const lastUserTranscriptRef = useRef("");
  const lastBotTranscriptRef = useRef("");
  const lastUserTranscriptTimeRef = useRef(0);
  const lastBotTranscriptTimeRef = useRef(0);

  const [callState, setCallState] = useState("idle");
  const [isMuted, setIsMuted] = useState(false);
  const [error, setError] = useState("");
  const [callStartTime, setCallStartTime] = useState(null);
  const [callDuration, setCallDuration] = useState(0);

  const updateCallState = (state) => {
    setCallState(state);

    if (onCallStateChange) {
      onCallStateChange(state);
    }
  };

  const sendTranscript = (role, text) => {
    const cleanText = String(text || "").trim();

    if (!cleanText) {
      return;
    }

    const now = Date.now();

    if (role === "user") {
      if (
        cleanText === lastUserTranscriptRef.current &&
        now - lastUserTranscriptTimeRef.current < 2000
      ) {
        return;
      }

      lastUserTranscriptRef.current = cleanText;
      lastUserTranscriptTimeRef.current = now;
    }

    if (role === "assistant") {
      if (
        cleanText === lastBotTranscriptRef.current &&
        now - lastBotTranscriptTimeRef.current < 2500
      ) {
        return;
      }

      lastBotTranscriptRef.current = cleanText;
      lastBotTranscriptTimeRef.current = now;
    }

    if (onTranscript) {
      onTranscript({
        role,
        text: cleanText,
        timestamp: new Date().toISOString(),
      });
    }
  };

  const formatDuration = (seconds) => {
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;

    return `${String(minutes).padStart(2, "0")}:${String(
      remainingSeconds
    ).padStart(2, "0")}`;
  };

  useEffect(() => {
    let interval;

    if (callState === "connected" && callStartTime) {
      interval = setInterval(() => {
        setCallDuration(
          Math.floor((Date.now() - callStartTime) / 1000)
        );
      }, 1000);
    }

    return () => {
      if (interval) {
        clearInterval(interval);
      }
    };
  }, [callState, callStartTime]);

  useEffect(() => {
    return () => {
      if (clientRef.current) {
        try {
          clientRef.current.disconnect();
        } catch (error) {
          console.error("Cleanup disconnect failed:", error);
        }

        clientRef.current = null;
      }

      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current.srcObject = null;

        if (audioRef.current.parentNode) {
          audioRef.current.parentNode.removeChild(audioRef.current);
        }

        audioRef.current = null;
      }
    };
  }, []);

  const startCall = async () => {
    try {
      setError("");

      lastUserTranscriptRef.current = "";
      lastBotTranscriptRef.current = "";
      lastUserTranscriptTimeRef.current = 0;
      lastBotTranscriptTimeRef.current = 0;

      updateCallState("connecting");

      const stream = await navigator.mediaDevices.getUserMedia({
        audio: true,
        video: false,
      });

      console.log("Microphone permission granted.");

      stream.getTracks().forEach((track) => {
        track.stop();
      });

      /*
       * Create a dedicated audio element for the remote bot audio.
       * This is intentionally outside the visible UI.
       */
      const audioElement = document.createElement("audio");

      audioElement.autoplay = true;
      audioElement.playsInline = true;
      audioElement.setAttribute("playsinline", "true");
      audioElement.setAttribute("autoplay", "true");
      audioElement.style.display = "none";

      document.body.appendChild(audioElement);
      audioRef.current = audioElement;

      const transport = new SmallWebRTCTransport();

      const client = new PipecatClient({
        transport,
        enableMic: true,
        enableCam: false,

        callbacks: {
          onConnected: () => {
            console.log("Pipecat connected.");
            setCallStartTime(Date.now());
            setCallDuration(0);
            updateCallState("connected");
          },

          onDisconnected: () => {
            console.log("Pipecat disconnected.");

            if (audioRef.current) {
              audioRef.current.pause();
              audioRef.current.srcObject = null;
            }

            updateCallState("ended");
            setIsMuted(false);
            clientRef.current = null;
          },

          onError: (event) => {
            console.error("Pipecat error:", event);

            setError(
              event?.message ||
                "Unable to connect to the voice assistant."
            );

            updateCallState("error");
          },

          /*
           * IMPORTANT:
           * This is the remote bot audio track.
           */
          onTrackStarted: async (track, participant) => {
            console.log(
              "Pipecat track started:",
              track,
              participant
            );

            if (!track || track.kind !== "audio") {
              return;
            }

            /*
             * Ignore our own microphone track.
             */
            if (participant?.local) {
              console.log("Ignoring local microphone track.");
              return;
            }

            console.log("REMOTE BOT AUDIO TRACK RECEIVED.");

            let audio = audioRef.current;

            if (!audio) {
              audio = document.createElement("audio");

              audio.autoplay = true;
              audio.playsInline = true;
              audio.setAttribute("playsinline", "true");
              audio.setAttribute("autoplay", "true");
              audio.style.display = "none";

              document.body.appendChild(audio);
              audioRef.current = audio;
            }

            try {
              const remoteStream = new MediaStream([track]);

              audio.srcObject = remoteStream;

              /*
               * Explicitly start playback.
               */
              await audio.play();

              console.log("BOT AUDIO PLAYBACK STARTED.");
            } catch (playError) {
              console.error(
                "BOT AUDIO PLAYBACK FAILED:",
                playError
              );

              setError(
                "Bot audio playback was blocked by the browser. Click the page once and try again."
              );
            }
          },

          onTrackStopped: (track, participant) => {
            console.log(
              "Pipecat track stopped:",
              track,
              participant
            );

            if (
              track?.kind === "audio" &&
              !participant?.local &&
              audioRef.current
            ) {
              audioRef.current.pause();
              audioRef.current.srcObject = null;
            }
          },

          onUserStartedSpeaking: () => {
            console.log("USER STARTED SPEAKING");
          },

          onUserStoppedSpeaking: () => {
            console.log("USER STOPPED SPEAKING");
          },

          onBotStartedSpeaking: () => {
            console.log("BOT STARTED SPEAKING");
          },

          onBotStoppedSpeaking: () => {
            console.log("BOT STOPPED SPEAKING");
          },

          /*
           * USER TRANSCRIPT
           */
          onUserTranscript: (data) => {
            console.log("USER TRANSCRIPT:", data);

            if (data?.final === false) {
              return;
            }

            sendTranscript("user", data?.text);
          },

          /*
           * IMPORTANT:
           * Use onBotOutput.
           *
           * Do NOT use onBotTranscript here.
           * onBotTranscript is deprecated and can cause duplicate
           * transcript handling when combined with botOutput.
           */
          onBotOutput: (data) => {
            console.log("BOT OUTPUT:", data);

            if (!data?.text) {
              return;
            }

            /*
             * Only display output that Pipecat considers spoken.
             * This prevents internal/non-spoken output from entering
             * the Live Activity feed.
             */
            if (data.spoken === false) {
              return;
            }

            sendTranscript("assistant", data.text);
          },

          onTransportStateChanged: (state) => {
            console.log(
              "Pipecat transport state:",
              state
            );
          },

          onBotReady: () => {
            console.log("NexovAI bot is ready.");
          },
        },
      });

      clientRef.current = client;

      console.log("Starting Pipecat bot connection...");

      await client.startBotAndConnect({
        endpoint: "http://localhost:7860/start",
      });

      console.log("Bot connection completed.");
      console.log(
        "Microphone enabled:",
        client.isMicEnabled
      );
    } catch (err) {
      console.error(
        "Failed to start Pipecat call:",
        err
      );

      setError(
        err?.message ||
          "Microphone or voice connection failed."
      );

      updateCallState("error");
      clientRef.current = null;

      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current.srcObject = null;

        if (audioRef.current.parentNode) {
          audioRef.current.parentNode.removeChild(
            audioRef.current
          );
        }

        audioRef.current = null;
      }
    }
  };

  const endCall = async () => {
    try {
      if (clientRef.current) {
        console.log("Ending Pipecat call...");

        await clientRef.current.disconnect();

        clientRef.current = null;
      }
    } catch (err) {
      console.error(
        "Failed to disconnect:",
        err
      );
    }

    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current.srcObject = null;

      if (audioRef.current.parentNode) {
        audioRef.current.parentNode.removeChild(
          audioRef.current
        );
      }

      audioRef.current = null;
    }

    updateCallState("ended");
    setIsMuted(false);
    setCallStartTime(null);
    setCallDuration(0);
  };

  const toggleMute = () => {
    const client = clientRef.current;

    if (!client) {
      return;
    }

    const nextMutedState = !isMuted;

    try {
      client.enableMic(!nextMutedState);

      setIsMuted(nextMutedState);

      console.log(
        nextMutedState
          ? "Microphone muted."
          : "Microphone enabled."
      );
    } catch (err) {
      console.error(
        "Unable to toggle microphone:",
        err
      );
    }
  };

  /*
   * IDLE / ENDED SCREEN
   */
  if (
    callState === "idle" ||
    callState === "ended"
  ) {
    return (
      <div className="call-card">
        <div className="call-card-header">
          <div>
            <div className="eyebrow">
              <Radio size={14} />
              VOICE ASSISTANT
            </div>

            <h2>Talk to NexovAI</h2>

            <p>
              Book, reschedule, or cancel a doctor
              appointment naturally by voice.
            </p>
          </div>
        </div>

        <div className="call-card-center">
          <div className="voice-orb">
            <Mic size={30} />
          </div>

          <div>
            <div className="call-status">
              Ready to connect
            </div>

            <div className="call-status-subtitle">
              Your microphone will be used during the call.
            </div>
          </div>
        </div>

        <button
          className="call-button"
          onClick={startCall}
        >
          <Phone size={20} />
          Start call
        </button>

        {callState === "ended" && (
          <div className="call-ended-message">
            Call ended. Start another call whenever you're ready.
          </div>
        )}

        {error && (
          <div className="call-error">
            <X size={16} />
            {error}
          </div>
        )}
      </div>
    );
  }

  /*
   * ACTIVE CALL SCREEN
   */
  return (
    <div className="call-card active-call-card">
      <div className="active-call-header">
        <div>
          <div className="active-call-status">
            <span className="active-dot"></span>

            {callState === "connecting"
              ? "Connecting..."
              : "Live call"}
          </div>

          <h2>NexovAI Doctor Assistant</h2>
        </div>

        <div className="active-call-header-right">
          <div className="call-timer">
            {formatDuration(callDuration)}
          </div>

          <button
            className="close-call-button"
            onClick={endCall}
            title="End call"
            aria-label="End call"
          >
            <X size={20} />
          </button>
        </div>
      </div>

      <div className="active-call-center">
        <div
          className={`voice-orb large-orb ${
            isMuted ? "muted-orb" : ""
          }`}
        >
          {isMuted ? (
            <MicOff size={38} />
          ) : (
            <Mic size={38} />
          )}
        </div>

        <div className="active-call-title">
          {callState === "connecting"
            ? "Connecting to NexovAI..."
            : isMuted
            ? "Microphone muted"
            : "NexovAI is listening"}
        </div>

        <div className="active-call-subtitle">
          {isMuted
            ? "Unmute your microphone to speak"
            : "Speak naturally — I'm listening"}
        </div>

        <div className="active-waveform">
          <span></span>
          <span></span>
          <span></span>
          <span></span>
          <span></span>
          <span></span>
          <span></span>
          <span></span>
          <span></span>
          <span></span>
          <span></span>
          <span></span>
        </div>
      </div>

      <div className="call-controls">
        <button
          className={`control-button ${
            isMuted ? "muted-control" : ""
          }`}
          onClick={toggleMute}
          title={
            isMuted
              ? "Turn microphone on"
              : "Mute microphone"
          }
        >
          {isMuted ? (
            <MicOff size={21} />
          ) : (
            <Mic size={21} />
          )}

          <span>
            {isMuted ? "Unmute" : "Mute"}
          </span>
        </button>

        <button
          className="end-call-button"
          onClick={endCall}
          title="End voice call"
        >
          <PhoneOff size={21} />
          <span>End call</span>
        </button>
      </div>

      {error && (
        <div className="call-error">
          <X size={16} />
          {error}
        </div>
      )}

      <div className="conversation-live">
        <div className="conversation-message">
          <div className="message-avatar">
            N
          </div>

          <div>
            <div className="message-role">
              NexovAI
            </div>

            <p>
              How can I assist you with a doctor
              appointment today?
            </p>
          </div>
        </div>

        <div className="conversation-hint">
          {isMuted
            ? "Microphone is off."
            : "Speak clearly into your microphone to continue."}
        </div>
      </div>
    </div>
  );
}

export default VoiceCall;