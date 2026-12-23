import platform

from kivy.utils import platform as kivy_platform


def get_system_info():

    info = {
        "platform": kivy_platform,
        "python_version": platform.python_version(),
        "android_version": None,
        "api_level": None
    }

    if kivy_platform == "android":

        from jnius import autoclass

        Version = autoclass("android.os.Build$VERSION")

        info["android_version"] = str(Version.RELEASE)
        info["api_level"] = int(Version.SDK_INT)

    return info
