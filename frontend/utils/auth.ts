// Utility functions for authentication

/**
 * Get the current user from local storage or cookies
 */
export const getCurrentUser = () => {
    if (typeof window !== 'undefined') {
        const userData = localStorage.getItem('better-auth-user');
        if (userData) {
            try {
                return JSON.parse(userData);
            } catch (error) {
                console.error('Error parsing user data:', error);
                return null;
            }
        }
    }
    return null;
};

/**
 * Check if the user is authenticated
 */
export const isAuthenticated = () => {
    if (typeof window !== 'undefined') {
        const token = localStorage.getItem('better-auth-token');
        return !!token;
    }
    return false;
};

/**
 * Store user data and token
 */
export const storeAuthData = (user: any, token: string) => {
    if (typeof window !== 'undefined') {
        localStorage.setItem('better-auth-user', JSON.stringify(user));
        localStorage.setItem('better-auth-token', token);
    }
};

/**
 * Clear authentication data
 */
export const clearAuthData = () => {
    if (typeof window !== 'undefined') {
        localStorage.removeItem('better-auth-user');
        localStorage.removeItem('better-auth-token');
    }
};

/**
 * Get auth token
 */
export const getAuthToken = () => {
    if (typeof window !== 'undefined') {
        return localStorage.getItem('better-auth-token');
    }
    return null;
};

/**
 * Set auth token
 */
export const setAuthToken = (token: string) => {
    if (typeof window !== 'undefined') {
        localStorage.setItem('better-auth-token', token);
    }
};