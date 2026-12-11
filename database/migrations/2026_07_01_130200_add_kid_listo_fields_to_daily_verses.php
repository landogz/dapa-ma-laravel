<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        // Columns may already exist on hosts that applied schema outside this migration.
        Schema::table('daily_verses', function (Blueprint $table) {
            if (! Schema::hasColumn('daily_verses', 'kid_listo_message')) {
                $table->text('kid_listo_message')->nullable()->after('verse_text');
            }
            if (! Schema::hasColumn('daily_verses', 'kid_listo_message_en')) {
                $table->text('kid_listo_message_en')->nullable()->after('kid_listo_message');
            }
            if (! Schema::hasColumn('daily_verses', 'verse_text_en')) {
                $table->text('verse_text_en')->nullable()->after('kid_listo_message_en');
            }
        });
    }

    public function down(): void
    {
        Schema::table('daily_verses', function (Blueprint $table) {
            $drop = [];
            foreach (['kid_listo_message', 'kid_listo_message_en', 'verse_text_en'] as $column) {
                if (Schema::hasColumn('daily_verses', $column)) {
                    $drop[] = $column;
                }
            }
            if ($drop !== []) {
                $table->dropColumn($drop);
            }
        });
    }
};
