<?php

namespace App\Support\Auth;

use Symfony\Component\HttpFoundation\Cookie;

final class AdminGateCookie
{
    public const NAME = 'dape_admin_gate';

    /**
     * Secure flag for admin helper cookies. Follows SESSION_SECURE_COOKIE when set,
     * so plain-http test servers can sign in; defaults to secure in production.
     */
    public static function secure(): bool
    {
        $configured = config('session.secure');

        return $configured === null ? app()->environment('production') : (bool) $configured;
    }

    public static function make(): Cookie
    {
        return cookie(
            self::NAME,
            '1',
            60 * 24 * 30,
            '/',
            null,
            self::secure(),
            true,
            true,
            'lax',
        );
    }

    public static function forget(): Cookie
    {
        return cookie()->forget(self::NAME);
    }
}
