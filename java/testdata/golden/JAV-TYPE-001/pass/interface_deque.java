// java-kind: library

package com.example;

import java.util.ArrayDeque;
import java.util.Deque;

public class InterfaceDeque {
    private Deque<String> items = new ArrayDeque<>();
    private Deque<String>[] groups;

    Deque<String> take(Deque<String> source) {
        return source;
    }

    record Holder(Deque<String> items) {
    }
}
