// java-kind: library

package com.example;

public class PublicNotAField {
    public PublicNotAField() {
    }

    public int count() {
        int local = 0;
        return local;
    }

    public static class Inner {
    }
}
