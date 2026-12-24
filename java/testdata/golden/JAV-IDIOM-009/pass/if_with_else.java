// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class IfWithElse {
    List<String> labelled(List<String> items) {
        List<String> names = new ArrayList<>();
        for (String item : items) {
            if (!item.isEmpty()) {
                names.add(item);
            } else {
                names.add("none");
            }
        }
        return names;
    }
}
