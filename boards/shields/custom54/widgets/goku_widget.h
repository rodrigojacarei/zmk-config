/*
 * Copyright (c) 2026 custom54
 * SPDX-License-Identifier: MIT
 */

#pragma once

#include <lvgl.h>
#include <zephyr/kernel.h>

struct zmk_widget_goku {
    sys_snode_t node;
    lv_obj_t *obj;
};

int zmk_widget_goku_init(struct zmk_widget_goku *widget, lv_obj_t *parent);
lv_obj_t *zmk_widget_goku_obj(struct zmk_widget_goku *widget);
