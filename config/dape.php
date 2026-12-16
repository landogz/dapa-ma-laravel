<?php

return [

    'show_demo_login' => env('DAPE_SHOW_DEMO_LOGIN', false),

    // false = skip the emailed 6-digit sign-in code (internal / http test servers only).
    'login_otp_enabled' => env('LOGIN_OTP_ENABLED', true),

    'mobile' => [
        'version' => env('MOBILE_APP_VERSION', '1.0.2'),
        'build' => (int) env('MOBILE_APP_BUILD', 4),
    ],

    /*
    |--------------------------------------------------------------------------
    | Demo login accounts (admin login page shortcuts)
    |--------------------------------------------------------------------------
    |
    | Shown when DAPE_SHOW_DEMO_LOGIN=true (including temporary production DEV),
    | or automatically on local/localhost. Password must match seeder.
    | Set DAPE_SHOW_DEMO_LOGIN=false before final production go-live.
    |
    */

    'demo_login_accounts' => [
        [
            'label' => 'Super Admin',
            'email' => 'superadmin@yopmail.com',
            'password' => 'password',
            'role' => 'super_admin',
        ],
        [
            'label' => 'Editor',
            'email' => 'editor@yopmail.com',
            'password' => 'password',
            'role' => 'editor',
        ],
        [
            'label' => 'Publisher',
            'email' => 'publisher@yopmail.com',
            'password' => 'password',
            'role' => 'publisher',
        ],
        [
            'label' => 'Analytics Viewer',
            'email' => 'analytics@yopmail.com',
            'password' => 'password',
            'role' => 'analytics_viewer',
        ],
    ],

];
