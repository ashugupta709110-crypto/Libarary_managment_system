// import axios from "axios";

// const api = axios.create({ baseURL: "http://127.0.0.1:5000/api" });

// api.interceptors.request.use((cfg) => {
//   const t = localStorage.getItem("token");
//   if (t) cfg.headers.Authorization = `Bearer ${t}`;
//   return cfg;
// });

// api.interceptors.response.use(
//   (r) => r,
//   (err) => {
//     if (err.response?.status === 401 && !err.config.url.includes("/login")) {
//       localStorage.removeItem("token");
//       window.location.reload();
//     }
//     return Promise.reject(err);
//   }
// );

// export default api;

// export const fmt = (d) => (d ? new Date(d).toLocaleDateString("en-IN") : "-");

// export const daysLate = (due) => {
//   const today = new Date(new Date().toDateString());
//   return Math.max(0, Math.floor((today - new Date(due)) / 86400000));
// };

// export const FINE_PER_DAY = 5;








import axios from "axios";

const api = axios.create({
  baseURL: "/api"
});

api.interceptors.request.use((cfg) => {
  const t = localStorage.getItem("token");
  if (t) cfg.headers.Authorization = `Bearer ${t}`;
  return cfg;
});

api.interceptors.response.use(
  (r) => r,
  (err) => {
    if (
      err.response?.status === 401 &&
      !err.config?.url?.includes("/login")
    ) {
      localStorage.removeItem("token");
      window.location.reload();
    }
    return Promise.reject(err);
  }
);

export default api;

export const fmt = (d) =>
  d ? new Date(d).toLocaleDateString("en-IN") : "-";

export const daysLate = (due) => {
  const today = new Date(new Date().toDateString());
  return Math.max(
    0,
    Math.floor((today - new Date(due)) / 86400000)
  );
};

export const FINE_PER_DAY = 5;
