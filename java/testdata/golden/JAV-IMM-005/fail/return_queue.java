// java-kind: library

package com.example;

import java.util.Queue;

public class ReturnQueue {
    private final Queue<String> names;

    public ReturnQueue(Queue<String> names) {
        this.names = names;
    }

    public Queue<String> names() {
        return names;
    }
}
