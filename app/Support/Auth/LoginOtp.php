<?php

namespace App\Support\Auth;

final class LoginOtp
{
    public static function required(): bool
    {
        if (! filter_var(config('dape.login_otp_enabled', true), FILTER_VALIDATE_BOOL)) {
            return false;
        }

        return ! app()->environment('local');
    }
}
