/**
 * 会员小程序请求封装（微信原生 + TDesign 组件）。
 *
 * 统一处理信封 {code,message,data}、登录态与错误提示；契约校验的是
 * 本文件返回的 data 载荷，因此所有页面都只通过 apiGet/apiPost 取数。
 */

export interface Envelope<T> {
  code: number;
  message: string;
  data: T;
}

const TOKEN_KEY = 'mini_token';
const BASE_URL_KEY = 'mini_api_base';

function baseUrl(): string {
  return (wx.getStorageSync(BASE_URL_KEY) as string) || 'https://mini.example.test';
}

function token(): string {
  return (wx.getStorageSync(TOKEN_KEY) as string) || '';
}

function request<T>(method: 'GET' | 'POST', path: string, data?: unknown): Promise<T> {
  return new Promise<T>((resolve, reject) => {
    wx.request({
      url: `${baseUrl()}${path}`,
      method,
      data: data as Record<string, unknown>,
      header: { 'X-Mini-Token': token() },
      timeout: 10000,
      success(res) {
        const body = res.data as Envelope<T>;
        if (res.statusCode === 401) {
          wx.reLaunch({ url: '/pages/entry/index' });
          reject(new Error('UNAUTHORIZED'));
          return;
        }
        if (res.statusCode >= 200 && res.statusCode < 300 && body && body.code === 0) {
          resolve(body.data);
          return;
        }
        reject(new Error((body && body.message) || `HTTP_${res.statusCode}`));
      },
      fail(err) {
        reject(new Error(err.errMsg || 'NETWORK_ERROR'));
      },
    });
  });
}

export function apiGet<T>(path: string, query?: Record<string, unknown>): Promise<T> {
  const qs = query
    ? '?' +
      Object.keys(query)
        .filter((k) => query[k] !== undefined && query[k] !== null)
        .map((k) => `${encodeURIComponent(k)}=${encodeURIComponent(String(query[k]))}`)
        .join('&')
    : '';
  return request<T>('GET', `${path}${qs}`);
}

export function apiPost<T>(path: string, body: Record<string, unknown>): Promise<T> {
  return request<T>('POST', path, body);
}

export function toastError(err: unknown): void {
  wx.showToast({ title: (err as Error).message || '请求失败', icon: 'none' });
}
