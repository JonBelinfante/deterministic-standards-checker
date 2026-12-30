// java-kind: library

package com.example;

import java.io.Serializable;

public class AnonymousNotJudged {
    Object make() {
        return new Serializable() {};
    }
}
