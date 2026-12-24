// java-kind: library

package com.example;

public class NotNameOrField {
    public String fromCall(String fallback) {
        return name() != null ? name() : fallback;
    }

    public String fromCallWithArgument(String key, String fallback) {
        return find(key) != null ? find(key) : fallback;
    }

    public String fromElement(String[] names, String fallback) {
        return names[0] != null ? names[0] : fallback;
    }

    private String name() {
        return "";
    }

    private String find(String key) {
        return key;
    }
}
