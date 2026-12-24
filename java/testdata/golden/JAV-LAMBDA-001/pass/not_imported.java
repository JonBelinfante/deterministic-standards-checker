// java-kind: library

package com.example;

public class NotImported {
    Comparator<String> make() {
        return new Comparator<String>() {
            @Override
            public int compare(String a, String b) {
                return 1;
            }
        };
    }
}
