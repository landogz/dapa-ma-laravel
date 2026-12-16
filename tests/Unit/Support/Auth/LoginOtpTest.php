<?php

namespace Tests\Unit\Support\Auth;

use App\Support\Auth\AdminGateCookie;
use App\Support\Auth\LoginOtp;
use Tests\TestCase;

class LoginOtpTest extends TestCase
{
    public function test_local_environment_skips_login_otp(): void
    {
        $this->app['env'] = 'local';

        $this->assertFalse(LoginOtp::required());
    }

    public function test_non_local_environments_require_login_otp(): void
    {
        $this->app['env'] = 'testing';
        $this->assertTrue(LoginOtp::required());

        $this->app['env'] = 'production';
        $this->assertTrue(LoginOtp::required());
    }

    public function test_login_otp_can_be_disabled_with_env_flag(): void
    {
        $this->app['env'] = 'production';
        config(['dape.login_otp_enabled' => false]);

        $this->assertFalse(LoginOtp::required());
    }

    public function test_admin_cookies_follow_session_secure_setting_on_http_servers(): void
    {
        $this->app['env'] = 'production';

        config(['session.secure' => null]);
        $this->assertTrue(AdminGateCookie::secure());

        config(['session.secure' => false]);
        $this->assertFalse(AdminGateCookie::secure());
        $this->assertFalse(AdminGateCookie::make()->isSecure());
    }
}
