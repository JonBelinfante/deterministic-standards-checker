// java-kind: library

package com.example;

import java.util.List;

public class DeclarationNotAList {
    int counted(List<String> items) {
        int total = 0;
        for (String item : items) {
            this.add(item);
        }
        return total;
    }
}
