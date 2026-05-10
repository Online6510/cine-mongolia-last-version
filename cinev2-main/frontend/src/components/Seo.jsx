import { Helmet } from "react-helmet-async";

const DEFAULT_OG = "https://images.pexels.com/photos/9807584/pexels-photo-9807584.jpeg?auto=compress&cs=tinysrgb&w=1200";

export default function Seo({ title, description, image, type = "website", schema }) {
  const fullTitle = title ? `${title} · CINE MONGOLIA` : "CINE MONGOLIA — Премиум кино платформ";
  const desc = description || "Монголын тэргүүлэх онлайн кино платформ. Шилдэг кинонууд, цуврал, Premium контент.";
  const og = image || DEFAULT_OG;
  return (
    <Helmet>
      <title>{fullTitle}</title>
      <meta name="description" content={desc} />
      <meta property="og:title" content={fullTitle} />
      <meta property="og:description" content={desc} />
      <meta property="og:image" content={og} />
      <meta property="og:type" content={type} />
      <meta name="twitter:card" content="summary_large_image" />
      <meta name="twitter:title" content={fullTitle} />
      <meta name="twitter:description" content={desc} />
      <meta name="twitter:image" content={og} />
      {schema && <script type="application/ld+json">{JSON.stringify(schema)}</script>}
    </Helmet>
  );
}
