// java-kind: library

package com.example;

import java.util.PriorityQueue;
import java.util.Queue;

public class InterfaceQueue {
    private Queue<String> waiting = new PriorityQueue<>();
    private Queue<String>[] groups;

    Queue<String> take(Queue<String> source) {
        return source;
    }

    record Holder(Queue<String> waiting) {
    }
}
