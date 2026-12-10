import tseslint from "typescript-eslint";

export default tseslint.config({
  // Type-aware rules apply to TypeScript only, not to this config file.
  files: ["**/*.{ts,mts,tsx}"],
  extends: [...tseslint.configs.recommendedTypeChecked],
  languageOptions: {
    parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname },
  },
  rules: {
    "@typescript-eslint/no-explicit-any": "error",
    "@typescript-eslint/no-non-null-assertion": "error",
    "@typescript-eslint/consistent-type-assertions": ["error", { assertionStyle: "never" }],
    "@typescript-eslint/no-floating-promises": "error",
  },
});
