// java-kind: library

package com.example;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

public class ModernTypes {
    private final List<String> names = new ArrayList<>();
    private final Deque<String> pending = new ArrayDeque<>();
    private final Map<String, String> shared = new ConcurrentHashMap<>();
    private final StringBuilder text = new StringBuilder();
}
