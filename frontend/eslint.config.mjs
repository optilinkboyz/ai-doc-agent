import nextPlugin from "eslint-config-next";

const config = [
  ...nextPlugin,
  {
    rules: {
      // Our auth state is intentionally SSR-safe: state starts at a value
      // that matches the server render, and only changes inside an effect
      // once `window`/localStorage are available. That's exactly what this
      // rule otherwise nudges you away from.
      "react-hooks/set-state-in-effect": "off",
    },
  },
];

export default config;
