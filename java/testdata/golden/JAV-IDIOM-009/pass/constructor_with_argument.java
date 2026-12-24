// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class ConstructorWithArgument {
    List<String> extended(List<String> seed, List<String> items) {
        List<String> names = new ArrayList<>(seed);
        for (String item : items) {
            names.add(item.trim());
        }
        return names;
    }
}
