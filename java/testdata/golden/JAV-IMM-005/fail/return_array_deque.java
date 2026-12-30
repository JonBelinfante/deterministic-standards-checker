// java-kind: library

package com.example;

import java.util.ArrayDeque;

public class ReturnArrayDeque {
    private final ArrayDeque<String> names;

    public ReturnArrayDeque(ArrayDeque<String> names) {
        this.names = names;
    }

    public ArrayDeque<String> names() {
        return names;
    }
}
