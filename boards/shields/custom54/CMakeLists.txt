if(CONFIG_ZMK_DISPLAY)
    target_include_directories(app PRIVATE
        ${ZEPHYR_LVGL_MODULE_DIR}
        ${ZEPHYR_BASE}/lib/gui/lvgl/
        ${ZEPHYR_BASE}/drivers
        ${CMAKE_SOURCE_DIR}/include
        ${CMAKE_CURRENT_SOURCE_DIR}
    )
    target_sources(app PRIVATE
        widgets/goku_images.c
        widgets/goku_widget.c
    )

    if(CONFIG_ZMK_SPLIT_ROLE_CENTRAL)
        target_sources(app PRIVATE central_goku_overlay.c)
    else()
        target_sources(app PRIVATE peripheral_status_screen.c)
    endif()
endif()
