// The website. Its pages (src/content/docs/) and menu (src/generated/sidebar.json)
// are written by the Python pipeline: run `uv run python -m pipeline` first.
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import { existsSync, readFileSync } from 'node:fs';

const sidebarFile = new URL('./src/generated/sidebar.json', import.meta.url);
const sidebar = existsSync(sidebarFile) ? JSON.parse(readFileSync(sidebarFile, 'utf8')) : [];

export default defineConfig({
  // Set by the robot for GitHub Pages, e.g. SITE_URL=https://<org>.github.io BASE_PATH=/km_knowledge_base
  site: process.env.SITE_URL || undefined,
  base: process.env.BASE_PATH || undefined,
  integrations: [
    starlight({
      title: 'Βάση Γνώσης ABC',
      defaultLocale: 'root',
      locales: { root: { label: 'Ελληνικά', lang: 'el' } },
      sidebar,
      pagination: false,
    }),
  ],
});
