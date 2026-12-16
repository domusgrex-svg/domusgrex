import { useRef } from "react";
import { motion, useReducedMotion, useScroll, useSpring, useTransform } from "framer-motion";

const easeOut = [0.22, 1, 0.36, 1];

export function Reveal({ children, delay = 0, y = 26, className, once = true }) {
  const reduce = useReducedMotion();
  return (
    <motion.div
      className={className}
      initial={reduce ? false : { opacity: 0, y }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once, margin: "-70px" }}
      transition={{ duration: 0.65, delay, ease: easeOut }}
    >
      {children}
    </motion.div>
  );
}

export function Stagger({ children, className, delay = 0, step = 0.08 }) {
  const reduce = useReducedMotion();
  return (
    <motion.div
      className={className}
      initial="hidden"
      whileInView="visible"
      viewport={{ once: true, margin: "-70px" }}
      variants={reduce ? undefined : { hidden: {}, visible: { transition: { staggerChildren: step, delayChildren: delay } } }}
    >
      {children}
    </motion.div>
  );
}

export function StaggerItem({ children, className, y = 22 }) {
  const reduce = useReducedMotion();
  return (
    <motion.div
      className={className}
      variants={reduce ? undefined : { hidden: { opacity: 0, y }, visible: { opacity: 1, y: 0, transition: { duration: 0.6, ease: easeOut } } }}
    >
      {children}
    </motion.div>
  );
}

// Masked line-by-line reveal for hero headlines.
export function MaskedLines({ lines, className, lineClassName, delay = 0.15 }) {
  const reduce = useReducedMotion();
  return (
    <span className={className}>
      {lines.map((line, i) => (
        <span key={i} className="block overflow-hidden pb-[0.14em] -mb-[0.14em]">
          <motion.span
            className={`block ${lineClassName || ""}`}
            initial={reduce ? false : { y: "115%", opacity: 0.2 }}
            animate={{ y: "0%", opacity: 1 }}
            transition={{ duration: 0.95, delay: delay + i * 0.11, ease: easeOut }}
          >
            {line}
          </motion.span>
        </span>
      ))}
    </span>
  );
}

export function Parallax({ children, strength = 40, className }) {
  const ref = useRef(null);
  const reduce = useReducedMotion();
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start end", "end start"] });
  const y = useTransform(scrollYProgress, [0, 1], [strength, -strength]);
  return (
    <div ref={ref} className={className}>
      <motion.div style={reduce ? undefined : { y }}>{children}</motion.div>
    </div>
  );
}

// Thin reading-progress rule pinned under the header.
export function ScrollProgress({ className = "" }) {
  const { scrollYProgress } = useScroll();
  const reduce = useReducedMotion();
  const width = useSpring(scrollYProgress, { stiffness: 140, damping: 26, restDelta: 0.001 });
  return (
    <motion.div
      aria-hidden="true"
      className={`h-[2px] origin-left bg-gradient-to-r from-navy via-teal-deep to-teal-aqua ${className}`}
      style={{ scaleX: reduce ? 0 : width }}
    />
  );
}

export { easeOut };
