// java-kind: library

package com.example;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

public class OtherCollection {
    Set<String> trimmed(List<String> items) {
        Set<String> names = new HashSet<>();
        for (String item : items) {
            names.add(item.trim());
        }
        return names;
    }
}
