// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.LinkedList;
import java.util.List;

public class TwoLoops {
    List<String> first(List<String> items) {
        List<String> names = new ArrayList<>();
        for (String item : items) {
            names.add(item.trim());
        }
        return names;
    }

    List<String> second(List<String> items) {
        List<String> names = new LinkedList<>();
        for (String item : items) {
            names.add(item.trim());
        }
        return names;
    }
}
