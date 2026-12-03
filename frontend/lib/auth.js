import { UserManager, WebStorageStateStore } from "oidc-client-ts";

let manager;

export function getAuth() {
  if (!manager) {
    manager = new UserManager({
      authority: "http://localhost:8090/realms/authguard",
      client_id: "authguard-dashboard",
      redirect_uri: "http://localhost:3010/callback",
      response_type: "code",
      post_logout_redirect_uri: "http://localhost:3010/",
      scope: "openid profile email",
      automaticSilentRenew: true,
      userStore: new WebStorageStateStore({
        store: window.sessionStorage
      })
    });
  }
  return manager;
}


