/**
 * Astro Middleware for Authentication
 *
 * This middleware checks for an authentication cookie on incoming requests.
 * - It allows unauthenticated access to the login page and specific auth API routes.
 * - If a user is already authenticated and tries to access the login page,
 *   it redirects them to a designated "welcome" or dashboard page.
 * - For all other pages, if the user is not authenticated, it redirects them to the login page.
 * - If authenticated, it allows the request to proceed.
 *
 * @param {object} context - The Astro middleware context object.
 * @param {AstroCookies} context.cookies - Helper for reading and writing cookies.
 * @param {URL} context.url - The URL of the incoming request.
 * @param {Function} context.redirect - Function to issue a redirect response.
 * @param {object} context.locals - An object to pass data from middleware to pages/endpoints.
 * @param {Function} next - Function to call the next middleware or page/endpoint.
 */
export async function onRequest({ cookies, url, redirect, locals }, next) {
  const { pathname } = url;

  const AUTH_COOKIE_NAME = 'access_token'; // The name of your HTTP-only authentication cookie
  const LOGIN_PATH = '/';                  // The path to your login page
  const WELCOME_PATH = '/welcome';         // The path to redirect authenticated users to (e.g., dashboard, welcome page)

  const sessionCookie = cookies.get(AUTH_COOKIE_NAME); // AstroCookies.get() returns an AstroCookie object or undefined

  if (pathname === LOGIN_PATH) {
    if (sessionCookie) {
      // User is already logged in, redirect them from the login page to the welcome/dashboard page
      return redirect(WELCOME_PATH, 302); // 302 Found: common for this scenario
    }
    // User is not logged in, allow access to the login page
    return next();
  }

  if (!sessionCookie) {
    // User is not logged in and trying to access a protected page, redirect to login
    return redirect(LOGIN_PATH, 307); // 307 Temporary Redirect: preserves method for the new request
  }

  return next(); // Proceed to the requested protected page
}