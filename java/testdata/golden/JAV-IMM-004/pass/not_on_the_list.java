// java-kind: library

package com.example;

import java.util.IdentityHashMap;
import java.util.Map;
import java.util.PriorityQueue;
import java.util.Queue;

public class NotOnTheList {
    private static final Queue<String> PENDING = new PriorityQueue<>();
    private static final Map<String, String> IDENTITY = new IdentityHashMap<>();
}
