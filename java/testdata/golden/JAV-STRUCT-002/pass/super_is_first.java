// java-kind: library

package com.example;

public class SuperIsFirst extends Base {
    SuperIsFirst(int size) {
        super(clamp(size));
    }

    SuperIsFirst() {
        this(1);
    }

    static int clamp(int size) {
        return Math.max(size, 1);
    }
}
