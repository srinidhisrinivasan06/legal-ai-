import { clearAuthToken, getAuthToken, storeAuthToken } from "@/lib/api";

export function setSessionToken(token: string) {
  storeAuthToken(token);
}

export function getSessionToken() {
  return getAuthToken();
}

export function removeSessionToken() {
  clearAuthToken();
}