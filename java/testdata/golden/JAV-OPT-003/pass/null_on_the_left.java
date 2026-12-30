// java-kind: library

package com.example;

public class NullOnTheLeft {
    public String nullFirst(String name, String fallback) {
        return null != name ? name : fallback;
    }

    public String nullEqualFirst(String name, String fallback) {
        return null == name ? fallback : name;
    }

    public String parenthesised(String name, String fallback) {
        return (name != null) ? name : fallback;
    }
}
