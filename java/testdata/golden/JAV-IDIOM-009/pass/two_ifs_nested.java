// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class TwoIfsNested {
    List<String> selected(List<String> items) {
        List<String> names = new ArrayList<>();
        for (String item : items) {
            if (!item.isEmpty()) {
                if (item.length() > 2) {
                    names.add(item);
                }
            }
        }
        return names;
    }
}
