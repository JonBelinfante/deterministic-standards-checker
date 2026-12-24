// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class IfWithExtraStatement {
    List<String> selected(List<String> items) {
        List<String> names = new ArrayList<>();
        for (String item : items) {
            if (!item.isEmpty()) {
                names.add(item);
                log(item);
            }
        }
        return names;
    }
}
