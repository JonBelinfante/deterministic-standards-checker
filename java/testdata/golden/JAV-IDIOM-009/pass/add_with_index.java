// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class AddWithIndex {
    List<String> reversed(List<String> items) {
        List<String> names = new ArrayList<>();
        for (String item : items) {
            names.add(0, item);
        }
        return names;
    }
}
