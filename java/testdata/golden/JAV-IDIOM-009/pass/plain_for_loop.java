// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class PlainForLoop {
    List<String> trimmed(List<String> items) {
        List<String> names = new ArrayList<>();
        for (int index = 0; index < items.size(); index++) {
            names.add(items.get(index).trim());
        }
        return names;
    }
}
