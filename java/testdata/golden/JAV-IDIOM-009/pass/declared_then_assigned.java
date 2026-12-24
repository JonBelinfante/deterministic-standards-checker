// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class DeclaredThenAssigned {
    List<String> trimmed(List<String> items) {
        List<String> names;
        names = new ArrayList<>();
        for (String item : items) {
            names.add(item.trim());
        }
        return names;
    }
}
