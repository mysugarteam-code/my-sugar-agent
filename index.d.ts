export interface ClientOptions { baseUrl?: string; sandbox?: boolean; userAgent?: string; timeoutMs?: number; }
export interface ListArticlesParams { q?: string; category?: number; limit?: number; cursor?: string; }
export interface AskOptions { limit?: number; summarize?: boolean; idempotencyKey?: string; }
export declare class MySugarError extends Error { status: number; code?: string; problem?: unknown; }
export interface MySugarClient {
  baseUrl: string;
  index(): Promise<any>;
  getSiteInfo(): Promise<any>;
  getPlans(): Promise<any>;
  getJoinSteps(): Promise<any>;
  listArticles(p?: ListArticlesParams): Promise<any>;
  getArticle(id: number | string): Promise<any>;
  listCategories(): Promise<any>;
  listFaqs(p?: { q?: string }): Promise<any>;
  ask(query: string, p?: AskOptions): Promise<any>;
}
export declare function createClient(opts?: ClientOptions): MySugarClient;
export declare const PRODUCTION: string;
export declare const SANDBOX: string;
