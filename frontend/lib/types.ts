export interface CardSummary {
  id: number;
  year: number;
  brand: string;
  set_name: string;
  card_number: string;
  player: string;
}

export interface Variation {
  id: number;
  parallel: string;
  print_run: number | null;
  autograph: boolean;
  relic: boolean;
}

export interface Card extends CardSummary {
  sport: string;
  team: string | null;
  rookie: boolean;
  image_front_url: string | null;
  image_back_url: string | null;
  variations: Variation[];
}

export interface OCRExtraction {
  card_number: string | null;
  set_name: string | null;
  year: number | null;
  serial_number: string | null;
  copyright_year: number | null;
  raw_text_front: string | null;
  raw_text_back: string | null;
}

export interface ScanCandidate {
  card: CardSummary;
  score: number;
  reasons: string[];
}

export interface ScanResponse {
  best_match: ScanCandidate | null;
  candidates: ScanCandidate[];
  ocr: OCRExtraction;
  needs_disambiguation: boolean;
}

export interface Sale {
  marketplace: string;
  external_id: string;
  title: string;
  sold_at: string | null;
  is_active: boolean;
  price_cents: number;
  shipping_cents: number | null;
  currency: string;
  grade: string | null;
  grading_company: string | null;
  url: string | null;
}

export interface PriceBucket {
  grade: string;
  n: number;
  median_cents: number;
  mean_cents: number;
  min_cents: number;
  max_cents: number;
  last_90_trend_pct: number | null;
}

export interface CompsResponse {
  card_id: number;
  variation_id: number | null;
  sales: Sale[];
  buckets: PriceBucket[];
  sources: string[];
  generated_at: string;
}

export interface Projection {
  horizon: "day1" | "m1" | "m6";
  projected_cents: number;
  low_cents: number | null;
  high_cents: number | null;
  confidence: number | null;
  methodology: string | null;
}

export interface ReleaseConfiguration {
  id: number;
  configuration: string;
  msrp_cents: number | null;
  pack_count: number | null;
  cards_per_pack: number | null;
  projections: Projection[];
}

export interface Release {
  id: number;
  sport: string;
  brand: string;
  product: string;
  year: number;
  release_date: string;
  checklist_url: string | null;
  announcement_url: string | null;
  rookie_class_score: number | null;
  product_tier: string | null;
  configurations: ReleaseConfiguration[];
}
