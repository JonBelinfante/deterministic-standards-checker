// java-kind: library

package com.example;

import java.util.LinkedList;
import java.util.List;

public class ExplicitLinkedList {
    List<String> trimmed(List<String> items) {
        List<String> names = new LinkedList<String>();
        for (String item : items) {
            names.add(item.trim());
        }
        return names;
    }
}
