// java-kind: library

package com.example;

import java.util.Deque;

public class ReturnDeque {
    private final Deque<String> names;

    public ReturnDeque(Deque<String> names) {
        this.names = names;
    }

    public Deque<String> names() {
        return names;
    }
}
