// java-kind: library

package com.example;

import com.example.other.Holder;

public class ResourceRepeated {
    void run() throws Exception {
        try (Holder<String> holder = new Holder<String>()) {
        }
    }
}
