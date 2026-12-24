// java-kind: library

package com.example;

public class StaticNotAField {
    static {
        int local = 0;
    }

    public static int count() {
        int local = 0;
        return local;
    }

    public static class Inner {
    }
}
