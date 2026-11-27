import { useEffect, useState } from "react";
import {
  Activity,
  CalendarDays,
  Clock3,
  HeartPulse,
  ShieldCheck,
  Stethoscope,
  Users,
} from "lucide-react";

import VoiceCall from "./components/VoiceCall";
import "./index.css";

const API_BASE_URL = "http://localhost:8000";

function formatAppointmentTime(time) {
  if (!time) return "";

  const [hours, minutes] = time.split(":");
  const hour = Number(hours);

  const suffix = hour >= 12 ? "PM" : "AM";
  const displayHour = hour % 12 || 12;

  return `${displayHour}:${minutes} ${suffix}`;
}

function formatAppointmentDate(date) {
  if (!date) {
    return {
      month: "",
      day: "",
    };
  }

  const appointmentDate = new Date(`${date}T00:00:00`);

  return {
    month: appointmentDate
      .toLocaleString("en-US", {
        month: "short",
      })
      .toUpperCase(),

    day: appointmentDate.getDate(),
  };
}

function formatPhone(phone) {
  if (!phone) return "";

  const digits = String(phone).replace(/\D/g, "");

  if (digits.length === 10) {
    return `${digits.slice(0, 3)}-${digits.slice(
      3,
      6
    )}-${digits.slice(6)}`;
  }

  return phone;
}

function getDoctorInitials(name) {
  if (!name) return "DR";

  const words = name
    .replace("Dr.", "")
    .trim()
    .split(" ")
    .filter(Boolean);

  if (words.length >= 2) {
    return `${words[0][0]}${words[1][0]}`.toUpperCase();
  }

  return words[0].slice(0, 2).toUpperCase();
}

function App() {
  const [callState, setCallState] = useState("idle");

  const [transcript, setTranscript] = useState([]);

  const [dashboardData, setDashboardData] = useState({
    doctors: [],
    appointments: [],
    stats: {
      doctors: 0,
      available_slots: 0,
      booked_appointments: 0,
    },
  });

  const [loadingDashboard, setLoadingDashboard] =
    useState(true);

  const [dashboardError, setDashboardError] =
    useState("");

  const isCallActive =
    callState === "connecting" ||
    callState === "connected";

  const loadDashboard = async () => {
    try {
      setDashboardError("");

      const response = await fetch(
        `${API_BASE_URL}/api/dashboard`
      );

      if (!response.ok) {
        throw new Error(
          "Unable to load dashboard data."
        );
      }

      const data = await response.json();

      setDashboardData(data);
    } catch (error) {
      console.error(
        "Dashboard API error:",
        error
      );

      setDashboardError(
        "Unable to connect to the appointment database."
      );
    } finally {
      setLoadingDashboard(false);
    }
  };

  useEffect(() => {
    loadDashboard();
  }, []);

  const handleCallStateChange = (state) => {
    setCallState(state);

    if (state === "connecting") {
      setTranscript([]);
    }

    if (state === "ended") {
      setTimeout(() => {
        loadDashboard();
      }, 800);
    }
  };

  const handleTranscriptMessage = (message) => {
    if (!message || !message.text) {
      return;
    }

    const cleanText = String(message.text).trim();

    if (!cleanText) {
      return;
    }

    setTranscript((previous) => {
      /*
       * Extra protection against duplicate transcript
       * events reaching the dashboard.
       */
      const lastMessage =
        previous[previous.length - 1];

      if (
        lastMessage &&
        lastMessage.role === message.role &&
        lastMessage.text === cleanText
      ) {
        return previous;
      }

      return [
        ...previous,
        {
          ...message,
          id: `${Date.now()}-${previous.length}`,
          text: cleanText,
        },
      ];
    });
  };

  const doctors = dashboardData.doctors || [];

  const appointments =
    dashboardData.appointments || [];

  const stats = dashboardData.stats || {};

  const bookedAppointments =
    appointments.filter(
      (appointment) =>
        appointment.status === "booked"
    );

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">
            <HeartPulse
              size={22}
              strokeWidth={2.4}
            />
          </div>

          <div>
            <div className="brand-name">
              NexovAI
            </div>

            <div className="brand-subtitle">
              Doctor Assistant
            </div>
          </div>
        </div>

        <nav className="nav">
          <button className="nav-item active">
            <Activity size={18} />
            <span>Overview</span>
          </button>

          <button className="nav-item">
            <CalendarDays size={18} />
            <span>Appointments</span>
          </button>

          <button className="nav-item">
            <Users size={18} />
            <span>Doctors</span>
          </button>
        </nav>

        <div className="sidebar-footer">
          <div className="status-dot" />

          <div>
            <div className="system-status">
              System operational
            </div>

            <div className="system-detail">
              {isCallActive
                ? "Voice agent connected"
                : "Voice agent ready"}
            </div>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <div className="eyebrow">
              VOICE CARE PLATFORM
            </div>

            <h1>Good evening</h1>

            <p>
              Manage appointments through the
              NexovAI voice assistant.
            </p>
          </div>

          <div className="topbar-actions">
            <div className="secure-badge">
              <ShieldCheck size={16} />
              Secure session
            </div>

            <div className="avatar">
              ER
            </div>
          </div>
        </header>

        {dashboardError && (
          <div
            className="call-error"
            style={{
              marginBottom: "18px",
            }}
          >
            {dashboardError}
          </div>
        )}

        <section className="stats-grid">
          <div className="stat-card">
            <div className="stat-icon">
              <Activity size={18} />
            </div>

            <div>
              <span className="stat-label">
                Voice calls
              </span>

              <strong>
                {isCallActive ? "1" : "—"}
              </strong>

              <small>
                {isCallActive
                  ? "Active session"
                  : "Session activity"}
              </small>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon">
              <CalendarDays size={18} />
            </div>

            <div>
              <span className="stat-label">
                Appointments
              </span>

              <strong>
                {loadingDashboard
                  ? "—"
                  : stats.booked_appointments ??
                    0}
              </strong>

              <small>
                Currently booked
              </small>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon">
              <Stethoscope size={18} />
            </div>

            <div>
              <span className="stat-label">
                Doctors
              </span>

              <strong>
                {loadingDashboard
                  ? "—"
                  : stats.doctors ??
                    doctors.length}
              </strong>

              <small>
                Active
              </small>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon">
              <Clock3 size={18} />
            </div>

            <div>
              <span className="stat-label">
                Open slots
              </span>

              <strong>
                {loadingDashboard
                  ? "—"
                  : stats.available_slots ??
                    0}
              </strong>

              <small>
                Available in system
              </small>
            </div>
          </div>
        </section>

        <section className="dashboard-grid">
          <div className="left-column">
            <div className="section-heading">
              <div>
                <div className="section-kicker">
                  VOICE ASSISTANT
                </div>

                <h2>
                  Appointment call
                </h2>
              </div>

              <div
                className={`live-indicator ${
                  isCallActive
                    ? "live-active"
                    : ""
                }`}
              >
                <span />

                {callState ===
                "connecting"
                  ? "Connecting"
                  : callState ===
                      "connected"
                    ? "Live"
                    : "Ready"}
              </div>
            </div>

            <VoiceCall
              onCallStateChange={
                handleCallStateChange
              }

              /*
               * IMPORTANT:
               * VoiceCall.jsx uses onTranscript.
               * This must match exactly.
               */
              onTranscript={
                handleTranscriptMessage
              }
            />

            <div className="section-heading transcript-heading">
              <div>
                <div className="section-kicker">
                  LIVE ACTIVITY
                </div>

                <h2>
                  Conversation
                </h2>
              </div>

              <span className="muted-label">
                {callState ===
                "connected"
                  ? "Live"
                  : transcript.length > 0
                    ? "Recent"
                    : "Waiting for call"}
              </span>
            </div>

            <div className="transcript-card">
              {transcript.length > 0 ? (
                <div className="conversation-live">
                  {transcript.map(
                    (message) => (
                      <div
                        className={`conversation-message ${
                          message.role ===
                          "user"
                            ? "user-message"
                            : "assistant-message"
                        }`}
                        key={
                          message.id
                        }
                      >
                        <div className="message-avatar">
                          {message.role ===
                          "user"
                            ? "Y"
                            : "N"}
                        </div>

                        <div>
                          <span className="message-role">
                            {message.role ===
                            "user"
                              ? "You"
                              : "NexovAI"}
                          </span>

                          <p>
                            {
                              message.text
                            }
                          </p>
                        </div>
                      </div>
                    )
                  )}

                  {callState ===
                    "connected" && (
                    <div className="conversation-hint">
                      <span className="typing-dot" />
                      Listening for your response...
                    </div>
                  )}
                </div>
              ) : callState ===
                "connected" ? (
                <div className="conversation-live">
                  <div className="conversation-message assistant-message">
                    <div className="message-avatar">
                      N
                    </div>

                    <div>
                      <span className="message-role">
                        NexovAI
                      </span>

                      <p>
                        Hello! How can I
                        help you with your
                        appointment today?
                      </p>
                    </div>
                  </div>

                  <div className="conversation-hint">
                    <span className="typing-dot" />
                    Listening for your response...
                  </div>
                </div>
              ) : (
                <div className="empty-state">
                  <div className="empty-icon">
                    <Activity size={22} />
                  </div>

                  <h3>
                    No conversation yet
                  </h3>

                  <p>
                    Start a voice call to
                    see the live
                    conversation here.
                  </p>
                </div>
              )}
            </div>
          </div>

          <div className="right-column">
            <div className="section-heading">
              <div>
                <div className="section-kicker">
                  DOCTORS
                </div>

                <h2>
                  Available doctors
                </h2>
              </div>

              <span className="count-badge">
                {loadingDashboard
                  ? "—"
                  : doctors.length}
              </span>
            </div>

            <div className="doctor-list">
              {loadingDashboard ? (
                <div className="empty-state">
                  <p>
                    Loading doctors...
                  </p>
                </div>
              ) : doctors.length ===
                0 ? (
                <div className="empty-state">
                  <p>
                    No doctors found.
                  </p>
                </div>
              ) : (
                doctors.map(
                  (doctor) => (
                    <div
                      className="doctor-card"
                      key={doctor.id}
                    >
                      <div className="doctor-avatar">
                        {getDoctorInitials(
                          doctor.name
                        )}
                      </div>

                      <div className="doctor-details">
                        <strong>
                          {doctor.name}
                        </strong>

                        <span>
                          {
                            doctor.specialty
                          }
                        </span>
                      </div>

                      <div className="availability">
                        <span />
                        Available
                      </div>
                    </div>
                  )
                )
              )}
            </div>

            <div className="section-heading appointment-heading">
              <div>
                <div className="section-kicker">
                  SCHEDULE
                </div>

                <h2>
                  Recent appointments
                </h2>
              </div>

              <CalendarDays
                size={18}
                className="heading-icon"
              />
            </div>

            <div className="appointment-list">
              {loadingDashboard ? (
                <div className="empty-state">
                  <p>
                    Loading appointments...
                  </p>
                </div>
              ) : bookedAppointments.length ===
                0 ? (
                <div className="empty-state">
                  <div className="empty-icon">
                    <CalendarDays size={22} />
                  </div>

                  <h3>
                    No booked appointments
                  </h3>

                  <p>
                    Appointments booked
                    through the voice
                    assistant will appear
                    here.
                  </p>
                </div>
              ) : (
                bookedAppointments.map(
                  (appointment) => {
                    const appointmentDate =
                      formatAppointmentDate(
                        appointment.date
                      );

                    return (
                      <div
                        className="appointment-card"
                        key={
                          appointment.id
                        }
                      >
                        <div className="appointment-date">
                          <span>
                            {
                              appointmentDate.month
                            }
                          </span>

                          <strong>
                            {
                              appointmentDate.day
                            }
                          </strong>
                        </div>

                        <div className="appointment-info">
                          <strong>
                            {
                              appointment.doctor_name
                            }
                          </strong>

                          <span>
                            {
                              appointment.specialty
                            }{" "}
                            ·{" "}
                            {formatAppointmentTime(
                              appointment.time
                            )}
                          </span>

                          <small>
                            {formatPhone(
                              appointment.patient_phone
                            )}
                          </small>
                        </div>

                        <span className="appointment-status">
                          Booked
                        </span>
                      </div>
                    );
                  }
                )
              )}
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;