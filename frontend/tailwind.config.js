/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          DEFAULT: "#FF0091",
          dark: "#CC0074",
          light: "#FF5CB8",
        },
      },
    },
  },
  plugins: [],
};
