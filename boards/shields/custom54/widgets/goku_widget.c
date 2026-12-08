/*
 * Copyright (c) 2026 custom54
 * SPDX-License-Identifier: MIT
 */

#include <zephyr/kernel.h>
#include <zephyr/logging/log.h>
LOG_MODULE_DECLARE(zmk, CONFIG_ZMK_LOG_LEVEL);

#include <zmk/display.h>
#include <zmk/event_manager.h>

#if IS_ENABLED(CONFIG_ZMK_WPM)
#include <zmk/events/wpm_state_changed.h>
#include <zmk/wpm.h>
#endif

#include "goku_widget.h"

#define SRC(array) (const void **)array, sizeof(array) / sizeof(lv_img_dsc_t *)

static sys_slist_t widgets = SYS_SLIST_STATIC_INIT(&widgets);

LV_IMG_DECLARE(goku_idle);
LV_IMG_DECLARE(goku_charge1);
LV_IMG_DECLARE(goku_charge2);
LV_IMG_DECLARE(goku_beam);

static const lv_img_dsc_t *idle_imgs[] = {
    &goku_idle,
    &goku_idle,
    &goku_charge1,
    &goku_idle,
};

static const lv_img_dsc_t *charge_imgs[] = {
    &goku_idle,
    &goku_charge1,
    &goku_charge2,
    &goku_charge1,
};

static const lv_img_dsc_t *kamehameha_imgs[] = {
    &goku_idle,
    &goku_charge1,
    &goku_charge2,
    &goku_beam,
    &goku_beam,
};

#if IS_ENABLED(CONFIG_ZMK_WPM) && IS_ENABLED(CONFIG_ZMK_SPLIT_ROLE_CENTRAL)
struct goku_wpm_state {
    uint8_t wpm;
};

enum goku_anim_state {
    goku_state_none,
    goku_state_idle,
    goku_state_charge,
    goku_state_beam,
};

static enum goku_anim_state current_state = goku_state_none;

static void set_animation(lv_obj_t *animimg, struct goku_wpm_state state) {
    if (state.wpm < 5) {
        if (current_state != goku_state_idle) {
            lv_animimg_set_src(animimg, SRC(idle_imgs));
            lv_animimg_set_duration(animimg, 1800);
            lv_animimg_set_repeat_count(animimg, LV_ANIM_REPEAT_INFINITE);
            lv_animimg_start(animimg);
            current_state = goku_state_idle;
        }
    } else if (state.wpm < 45) {
        if (current_state != goku_state_charge) {
            lv_animimg_set_src(animimg, SRC(charge_imgs));
            lv_animimg_set_duration(animimg, 900);
            lv_animimg_set_repeat_count(animimg, LV_ANIM_REPEAT_INFINITE);
            lv_animimg_start(animimg);
            current_state = goku_state_charge;
        }
    } else {
        if (current_state != goku_state_beam) {
            lv_animimg_set_src(animimg, SRC(kamehameha_imgs));
            lv_animimg_set_duration(animimg, 750);
            lv_animimg_set_repeat_count(animimg, LV_ANIM_REPEAT_INFINITE);
            lv_animimg_start(animimg);
            current_state = goku_state_beam;
        }
    }
}

static struct goku_wpm_state goku_wpm_get_state(const zmk_event_t *eh) {
    struct zmk_wpm_state_changed *ev = as_zmk_wpm_state_changed(eh);
    return (struct goku_wpm_state){.wpm = ev ? ev->state : 0};
}

static void goku_wpm_update_cb(struct goku_wpm_state state) {
    struct zmk_widget_goku *widget;
    SYS_SLIST_FOR_EACH_CONTAINER(&widgets, widget, node) {
        set_animation(widget->obj, state);
    }
}

ZMK_DISPLAY_WIDGET_LISTENER(widget_goku, struct goku_wpm_state, goku_wpm_update_cb,
                            goku_wpm_get_state)
ZMK_SUBSCRIPTION(widget_goku, zmk_wpm_state_changed);
#endif

int zmk_widget_goku_init(struct zmk_widget_goku *widget, lv_obj_t *parent) {
    widget->obj = lv_animimg_create(parent);
    lv_obj_center(widget->obj);

    sys_slist_append(&widgets, &widget->node);

#if IS_ENABLED(CONFIG_ZMK_WPM) && IS_ENABLED(CONFIG_ZMK_SPLIT_ROLE_CENTRAL)
    widget_goku_init();
#else
    lv_animimg_set_src(widget->obj, SRC(kamehameha_imgs));
    lv_animimg_set_duration(widget->obj, 1800);
    lv_animimg_set_repeat_count(widget->obj, LV_ANIM_REPEAT_INFINITE);
    lv_animimg_start(widget->obj);
#endif

    return 0;
}

lv_obj_t *zmk_widget_goku_obj(struct zmk_widget_goku *widget) {
    return widget->obj;
}
