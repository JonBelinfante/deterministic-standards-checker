// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class FilteringLoop {
    List<String> nonEmpty(List<String> items) {
        List<String> names = new ArrayList<>();
        for (String item : items) {
            if (!item.isEmpty()) {
                names.add(item);
            }
        }
        return names;
    }
}
