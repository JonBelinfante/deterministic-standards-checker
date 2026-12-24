// java-kind: library

package com.example;

import java.util.List;

public class AnonymousMethodListedType {
    interface Source {
        List<String> read();
    }

    public Source make() {
        return new Source() {
            public List<String> read() {
                return null;
            }
        };
    }

    public String describe() {
        class Loader {
            List<String> load() {
                return null;
            }
        }
        return new Loader().toString();
    }
}
