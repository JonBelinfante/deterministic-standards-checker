// java-kind: library

package com.example;

public class NotTheForm {
    public String swapped(String name, String fallback) {
        return name != null ? fallback : name;
    }

    public String otherValue(String name, String other, String fallback) {
        return name != null ? other : fallback;
    }

    public String sameWhenNull(String name, String fallback) {
        return name == null ? name : fallback;
    }

    public String otherTest(String name, String other, String fallback) {
        return other != null ? name : fallback;
    }

    public int notNull(int count, int fallback) {
        return count != 0 ? count : fallback;
    }
}
