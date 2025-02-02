import importlib
import os
import sys


class PluginLoader:
    def __init__(self, plugin_directory="plugins"):
        self.plugin_directory = plugin_directory
        self.plugins = {}
        self.load_all_plugins()

    def load_plugin(self, plugin_name):
        """Dynamically loads a plugin by name."""
        try:
            module = importlib.import_module(f"{self.plugin_directory}.{plugin_name}")
            self.plugins[plugin_name] = module
            print(f"Loaded plugin: {plugin_name}")
        except Exception as e:
            print(f"Failed to load plugin {plugin_name}: {e}")

    def load_all_plugins(self):
        """Loads all plugins in the plugin directory."""
        if not os.path.exists(self.plugin_directory):
            os.makedirs(self.plugin_directory)
        sys.path.append(self.plugin_directory)

        for file in os.listdir(self.plugin_directory):
            if file.endswith(".py") and not file.startswith("_"):
                plugin_name = file[:-3]  # Remove .py extension
                self.load_plugin(plugin_name)

    def get_plugin(self, plugin_name):
        """Retrieves a loaded plugin."""
        return self.plugins.get(plugin_name, None)

    def list_plugins(self):
        """Lists all loaded plugins."""
        return list(self.plugins.keys())
