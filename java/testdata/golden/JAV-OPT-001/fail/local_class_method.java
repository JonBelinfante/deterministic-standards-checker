// java-kind: library

package com.example;

import java.util.List;

public class LocalClassMethod {
    public String describe() {
        class Loader {
            List<String> load() {
                return null;
            }
        }
        return new Loader().toString();
    }
}
