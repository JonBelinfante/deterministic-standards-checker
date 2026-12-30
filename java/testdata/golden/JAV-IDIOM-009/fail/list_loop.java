// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class ListLoop {
    List<String> trimmed(List<String> items) {
        List<String> names = new ArrayList<>();
        for (String item : items) {
            names.add(item.trim());
        }
        return names;
    }
}
