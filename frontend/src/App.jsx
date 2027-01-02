import Ops from "./pages/Ops";
import React, { useState, useEffect, createContext, useContext } from "react";
import {
  BrowserRouter,
  Routes,
  Route,
  Link,
  NavLink,
  Navigate,
  useNavigate,
} from "react-router-dom";
import {
  Clapperboard,
  Compass,
  Bookmark,
  UserRound,
  ChartNoAxesCombined,
  LogOut,
  Play,
  Check,
  ArrowRight,
  Search,
  History,
  SlidersHorizontal,
} from "lucide-react";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { api, apiRequest } from "./services/api";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Research from "./pages/ResearchDashboard";
import Feed from "./pages/Feed";
import "./drift.css";
export const Store = createContext();
const topics =
  "Technology Sports Nature Travel Food Animals Education Entertainment Science Lifestyle".split(
    " ",
  );
const nav = [
  ["/feed", Clapperboard, "Watch"],
  ["/catalog", Compass, "Explore"],
  ["/saved", Bookmark, "Saved"],
  ["/research", ChartNoAxesCombined, "Insights"],
  ["/profile", UserRound, "Profile"],
];
const blank = { like: [], dislike: [], save: [], follow: [], topics: [] };
function Studio() {
  const { user, logout } = useAuth(),
    [lib, set] = useState(blank),
    [videos, list] = useState([]),
    [err, error] = useState(""),
    [ready, done] = useState(!user);
  useEffect(() => {
    let alive = true;
    Promise.all([
      api.catalogPage({ limit: 500 }),
      api.catalogPage({ limit: 500, offset: 500 }),
      user ? apiRequest("/api/library") : blank,
    ])
      .then(([a, b, l]) => {
        if (alive) {
          list([...a, ...b]);
          set(l);
          done(true);
        }
      })
      .catch((e) => {
        if (alive) error(e.message);
      });
    return () => {
      alive = false;
    };
  }, []);
  async function change(body) {
    const l = await apiRequest("/api/library", { method: "POST", body });
    set(l);
    return l;
  }
  return (
    <Store.Provider value={{ videos, lib, change, user }}>
      <div className="studio">
        <aside className="rail">
          <Link className="brand" to="/feed">
            <i>
              <Play fill="currentColor" size={21} />
            </i>
            drift
          </Link>
          <nav>
            {nav.map(([to, I, label]) => (
              <NavLink key={to} to={to}>
                <I size={21} />
                {label}
              </NavLink>
            ))}
          </nav>
          <div className="account">
            {user ? (
              <>
                <Link to="/profile" className="person">
                  <b>{user.username[0]}</b>
                  {user.username}
                </Link>
                <button aria-label="Sign out" onClick={logout}>
                  <LogOut size={18} />
                </button>
              </>
            ) : (
              <Link className="primary" to="/login">
                Sign in <ArrowRight size={17} />
              </Link>
            )}
          </div>
        </aside>
        <div className="stage">
          {err ? (
            <div className="wrap">
              Could not sync. {err}{" "}
              <button onClick={() => location.reload()}>Retry</button>
            </div>
          ) : !ready ? (
            <p className="wrap">Syncing…</p>
          ) : (
            <Routes>
              <Route path="/admin" element={<Ops />} />
              <Route path="/feed" element={<Feed />} />
              <Route path="/topics" element={<Topics />} />
              <Route path="/catalog" element={<Explore />} />
              <Route path="/saved" element={<Profile key="saved" saved />} />
              <Route path="/profile" element={<Profile key="profile" />} />
              <Route path="/research" element={<Research />} />
              <Route path="/login" element={<Login />} />
              <Route path="/register" element={<Register />} />
              <Route path="*" element={<Navigate replace to="/feed" />} />
            </Routes>
          )}
        </div>
      </div>
    </Store.Provider>
  );
}
function Root() {
  const { user, loading } = useAuth();
  return loading ? null : <Studio key={user?.id || "guest"} />;
}
export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Root />
      </BrowserRouter>
    </AuthProvider>
  );
}
function Topics() {
  const { user, lib, change, videos } = useContext(Store),
    [chosen, pick] = useState(lib.topics),
    go = useNavigate(),
    [err, error] = useState("");
  if (!user) return <Navigate to="/login" />;
  async function finish(arr) {
    try {
      await change({ action: "topics", topics: arr });
      go(arr.length ? "/feed?mode=mix" : "/feed");
    } catch (e) {
      error(e.message);
    }
  }
  return (
    <section className="wrap">
      <small>YOUR MIX</small>
      <h1>What catches your eye?</h1>
      <p>Choose topics for My mix. For you learns separately from playback.</p>
      <div className="topicgrid">
        {topics.map((t) => (
          <button
            key={t}
            aria-pressed={chosen.includes(t)}
            onClick={() =>
              pick(
                chosen.includes(t)
                  ? chosen.filter((x) => x !== t)
                  : [...chosen, t],
              )
            }
          >
            <img
              src={videos.find((v) => v.category_name === t)?.thumbnail_url}
            />
            {t}
            {chosen.includes(t) && <Check />}
          </button>
        ))}
      </div>
      <div className="flex items-center gap-6">
        <button className="primary" onClick={() => finish(chosen)}>
          Continue <ArrowRight size={18} />
        </button>
        <button onClick={() => finish([])}>Clear & skip</button>
      </div>
      {err}
    </section>
  );
}
function Grid({ items }) {
  const [n, more] = useState(24);
  return (
    <>
      {!items.length && (
        <p>
          No clips here yet.{" "}
          <Link className="mint" to="/catalog">
            Explore videos
          </Link>
        </p>
      )}
      <div className="tiles">
        {items.slice(0, n).map((v) => (
          <Link key={v.id} to={"/feed?clip=" + v.id}>
            <div>
              <img loading="lazy" src={v.thumbnail_url} />
              <span>0:0{Math.round(v.duration_ms / 1000)}</span>
            </div>
            <strong>{v.title}</strong>
            <p>
              {v.category_name} · {v.creator}
            </p>
          </Link>
        ))}
      </div>
      {items.length > n && (
        <button className="pill" onClick={() => more(n + 24)}>
          Load more
        </button>
      )}
    </>
  );
}
function Explore() {
  const { videos } = useContext(Store),
    [term, search] = useState(""),
    [topic, pick] = useState("All");
  const rows = videos.filter(
    (v) =>
      (topic === "All" ||
        v.category_name === topic ||
        (topic === "Portrait" && v.portrait_url)) &&
      [v.title, v.creator, v.category_name, v.subcategory]
        .join(" ")
        .toLowerCase()
        .includes(term.trim().toLowerCase()),
  );
  return (
    <section className="wrap">
      <small>{videos.length.toLocaleString()} SHORTS</small>
      <h1>Explore</h1>
      <label className="search">
        <Search size={20} />
        <input
          type="search"
          placeholder="Search videos, topics or creators"
          value={term}
          onChange={(e) => search(e.target.value)}
        />
      </label>
      <div className="chips">
        {["All", "Portrait", ...topics].map((t) => (
          <button key={t} aria-pressed={topic === t} onClick={() => pick(t)}>
            {t}
          </button>
        ))}
      </div>
      <Grid key={term + topic} items={rows} />
    </section>
  );
}
function Profile({ saved }) {
  const { user, lib, videos, change } = useContext(Store),
    { logout } = useAuth(),
    [history, set] = useState([]),
    [tab, choose] = useState(saved ? "Saved" : "History"),
    [err, error] = useState("");
  useEffect(() => {
    if (user)
      api
        .getHistory(200)
        .then((a) =>
          set(
            a.filter(
              (i) =>
                ["completed", "next", "skipped"].includes(i.event_type) &&
                i.playing_time_ms > 0,
            ),
          ),
        )
        .catch((e) => error(e.message));
  }, []);
  if (!user)
    return (
      <section className="wrap">
        <h1>Your library</h1>
        <p>Sign in to save clips and view history.</p>
        <Link className="primary" to="/login">
          Sign in
        </Link>{" "}
        <Link to="/register">Create account</Link>
      </section>
    );
  const byId = (id) => videos.find((v) => v.id === id);
  return (
    <section className="wrap">
      <p>
        For you stores video IDs, play duration, actions and timestamps for
        recommendations and analytics. Turning this off stops future feed
        events. Existing history and saved items remain.
      </p>
      <small>MY LIBRARY</small>
      <h1>{saved ? "Saved clips" : user.username}</h1>
      <div className="flex gap-5 flex-wrap items-center">
        <Link to="/topics" className="pill">
          <SlidersHorizontal size={16} />
          Edit interests
        </Link>
        <button
          className="pill"
          onClick={() =>
            change({ action: "consent", enabled: !lib.consent }).catch((e) =>
              error(e.message),
            )
          }
        >
          {lib.consent ? "Stop saving feed activity" : "Enable feed history"}
        </button>
        <button onClick={logout}>Sign out</button>
      </div>
      <div className="chips">
        {["History", "Liked", "Saved", "Following", "Disliked"].map((t) => (
          <button key={t} aria-pressed={tab === t} onClick={() => choose(t)}>
            {t}
          </button>
        ))}
      </div>
      {err}
      {tab === "History" ? (
        <>
          <p>Plays from your last 200 feed events</p>
          {!history.length && "No plays yet."}
          {history.map((h) => (
            <Link
              className="rowclip"
              key={h.id}
              to={"/feed?clip=" + h.video_id}
            >
              <img src={byId(h.video_id)?.thumbnail_url} />
              <div>
                <strong>{h.video_title}</strong>
                <p>
                  {h.event_type} · {(h.playing_time_ms / 1000).toFixed(1)}s ·{" "}
                  {new Date(h.timestamp).toLocaleDateString()}
                </p>
              </div>
              <History size={18} />
            </Link>
          ))}
        </>
      ) : (
        <Grid
          key={tab}
          items={
            tab === "Following"
              ? videos.filter((v) => lib.follow.includes(v.creator))
              : lib[{ Saved: "save", Liked: "like", Disliked: "dislike" }[tab]]
                  .map(byId)
                  .filter(Boolean)
          }
        />
      )}
    </section>
  );
}
