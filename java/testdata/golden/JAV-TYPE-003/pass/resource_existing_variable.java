// java-kind: library

package com.example;

import com.example.other.Holder;

public class ResourceExistingVariable {
    void run(Holder<String> holder) throws Exception {
        try (holder) {
        }
    }
}
