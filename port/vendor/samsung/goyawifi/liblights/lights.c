/*
 * Lights HAL for the Samsung Galaxy Tab 3 Lite (SM-T110) running Android 1.6.
 * Screen backlight: /sys/class/backlight/panel, touch-key LEDs: sec_touchkey.
 */
#define LOG_TAG "lights"
#include <cutils/log.h>

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <errno.h>
#include <fcntl.h>
#include <pthread.h>

#include <hardware/lights.h>

#define PANEL_BRIGHTNESS     "/sys/class/backlight/panel/brightness"
#define PANEL_MAX_BRIGHTNESS "/sys/class/backlight/panel/max_brightness"
#define TOUCHKEY_BRIGHTNESS  "/sys/class/sec/sec_touchkey/brightness"

static pthread_mutex_t g_lock = PTHREAD_MUTEX_INITIALIZER;
static int g_max_brightness = -1;

static int write_int(const char *path, int value)
{
    char buf[16];
    int fd = open(path, O_WRONLY);
    if (fd < 0)
        return -errno;
    int len = snprintf(buf, sizeof(buf), "%d\n", value);
    int err = write(fd, buf, len) == len ? 0 : -errno;
    close(fd);
    return err;
}

static int read_int(const char *path, int def)
{
    char buf[16];
    int fd = open(path, O_RDONLY);
    if (fd < 0)
        return def;
    int len = read(fd, buf, sizeof(buf) - 1);
    close(fd);
    if (len <= 0)
        return def;
    buf[len] = '\0';
    return atoi(buf);
}

static int rgb_to_brightness(struct light_state_t const *state)
{
    int color = state->color & 0x00ffffff;
    return ((77 * ((color >> 16) & 0xff)) + (150 * ((color >> 8) & 0xff)) +
            (29 * (color & 0xff))) >> 8;
}

static int set_light_backlight(struct light_device_t *dev,
        struct light_state_t const *state)
{
    int brightness = rgb_to_brightness(state);
    int err;

    pthread_mutex_lock(&g_lock);
    if (g_max_brightness < 0)
        g_max_brightness = read_int(PANEL_MAX_BRIGHTNESS, 255);
    if (g_max_brightness > 0 && g_max_brightness != 255)
        brightness = brightness * g_max_brightness / 255;
    err = write_int(PANEL_BRIGHTNESS, brightness);
    pthread_mutex_unlock(&g_lock);
    return err;
}

static int set_light_buttons(struct light_device_t *dev,
        struct light_state_t const *state)
{
    int on = (state->color & 0x00ffffff) != 0;
    int err;

    pthread_mutex_lock(&g_lock);
    err = write_int(TOUCHKEY_BRIGHTNESS, on ? 1 : 0);
    pthread_mutex_unlock(&g_lock);
    return err;
}

static int set_light_noop(struct light_device_t *dev,
        struct light_state_t const *state)
{
    return 0;
}

static int close_lights(struct light_device_t *dev)
{
    free(dev);
    return 0;
}

static int open_lights(const struct hw_module_t *module, char const *name,
        struct hw_device_t **device)
{
    int (*set_light)(struct light_device_t *, struct light_state_t const *);

    if (!strcmp(LIGHT_ID_BACKLIGHT, name))
        set_light = set_light_backlight;
    else if (!strcmp(LIGHT_ID_BUTTONS, name))
        set_light = set_light_buttons;
    else if (!strcmp(LIGHT_ID_KEYBOARD, name) ||
             !strcmp(LIGHT_ID_BATTERY, name) ||
             !strcmp(LIGHT_ID_NOTIFICATIONS, name) ||
             !strcmp(LIGHT_ID_ATTENTION, name))
        set_light = set_light_noop;
    else
        return -EINVAL;

    struct light_device_t *dev = malloc(sizeof(struct light_device_t));
    if (!dev)
        return -ENOMEM;
    memset(dev, 0, sizeof(*dev));
    dev->common.tag = HARDWARE_DEVICE_TAG;
    dev->common.version = 0;
    dev->common.module = (struct hw_module_t *)module;
    dev->common.close = (int (*)(struct hw_device_t *))close_lights;
    dev->set_light = set_light;
    *device = (struct hw_device_t *)dev;
    return 0;
}

static struct hw_module_methods_t lights_module_methods = {
    .open = open_lights,
};

const struct hw_module_t HAL_MODULE_INFO_SYM = {
    .tag = HARDWARE_MODULE_TAG,
    .version_major = 1,
    .version_minor = 0,
    .id = LIGHTS_HARDWARE_MODULE_ID,
    .name = "SM-T110 lights module",
    .author = "Android 1.6 port",
    .methods = &lights_module_methods,
};
