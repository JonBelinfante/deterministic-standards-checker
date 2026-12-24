// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class StatementBetween {
    List<String> trimmed(List<String> items) {
        List<String> names = new ArrayList<>();
        int total = items.size();
        for (String item : items) {
            names.add(item.trim());
        }
        return names;
    }
}
