<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        // Columns may already exist on hosts that applied schema outside this migration.
        if (! Schema::hasColumn('daily_verses', 'kid_listo_message')) {
            Schema::table('daily_verses', function (Blueprint $table) {
                $table->text('kid_listo_message')->nullable()->after('verse_text');
            });
        }

        if (! Schema::hasColumn('daily_verses', 'kid_listo_message_en')) {
            Schema::table('daily_verses', function (Blueprint $table) {
                $table->text('kid_listo_message_en')->nullable()->after('kid_listo_message');
            });
        }

        if (! Schema::hasColumn('daily_verses', 'verse_text_en')) {
            Schema::table('daily_verses', function (Blueprint $table) {
                $table->text('verse_text_en')->nullable()->after('kid_listo_message_en');
            });
        }
    }

    public function down(): void
    {
        $drop = array_values(array_filter(
            ['kid_listo_message', 'kid_listo_message_en', 'verse_text_en'],
            fn (string $column) => Schema::hasColumn('daily_verses', $column)
        ));

        if ($drop === []) {
            return;
        }

        Schema::table('daily_verses', function (Blueprint $table) use ($drop) {
            $table->dropColumn($drop);
        });
    }
};
