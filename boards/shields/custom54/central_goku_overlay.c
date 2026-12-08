/*
 * Copyright (c) 2026 custom54
 * SPDX-License-Identifier: MIT
 */

#include <zephyr/init.h>
#include <zephyr/kernel.h>
#include <zmk/display.h>

#include "widgets/goku_widget.h"

static struct zmk_widget_goku central_goku_widget;
static struct k_work_delayable goku_attach_work;

static void goku_attach_handler(struct k_work *work) {
    lv_obj_t *screen = lv_scr_act();
    if (!zmk_display_is_initialized() || screen == NULL) {
        k_work_schedule_for_queue(zmk_display_work_q(), &goku_attach_work, K_MSEC(100));
        return;
    }

    zmk_widget_goku_init(&central_goku_widget, screen);
    lv_obj_align(zmk_widget_goku_obj(&central_goku_widget), LV_ALIGN_BOTTOM_RIGHT, 0, -9);
}

static int central_goku_overlay_init(void) {
    k_work_init_delayable(&goku_attach_work, goku_attach_handler);
    k_work_schedule_for_queue(zmk_display_work_q(), &goku_attach_work, K_MSEC(200));
    return 0;
}

SYS_INIT(central_goku_overlay_init, APPLICATION, 99);
