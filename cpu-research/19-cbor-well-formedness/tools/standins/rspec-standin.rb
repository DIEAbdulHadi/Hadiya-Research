# A small stand-in for the parts of RSpec 2 that cbor-ruby's specs use (rspec is one of its development
# dependencies, which I did not install): describe, it, let, `x.should == y`, `lambda { }.should raise_error`,
# `should_not raise_error`, `expect { }.to raise_error`. Usage: ruby -I lib rspec-standin.rb spec/a_spec.rb ...
module RSpec
  def self.configure; yield Struct.new(:x) { def expect_with(*) yield Struct.new(:syntax).new; end; def mock_with(*) yield Struct.new(:syntax).new; end }.new; end
  class Failure < StandardError; end
  class Group
    attr_reader :name, :lets, :parent
    def initialize(name, parent) @name, @parent, @lets = name, parent, {}; end
    def all_lets; (parent ? parent.all_lets : {}).merge(lets); end
    def full; [parent&.full, name].compact.join(" "); end
  end
  @tests = []; @stack = []
  class << self; attr_reader :tests, :stack; end
end
class Should
  def initialize(actual, neg) @actual, @neg = actual, neg; end
  def ==(e) ok = (@actual == e); raise RSpec::Failure, "expected #{e.inspect[0, 120]}, got #{@actual.inspect[0, 120]}" if ok == @neg; true; end
  def raise_error(*a) [:raise_error, a]; end
end
class Object
  def should(m = nil, *_)
    if m.is_a?(Array) && m[0] == :raise_error then __check_raise(self, m[1], false) else Should.new(self, false) end
  end
  def should_not(m = nil, *_)
    if m.is_a?(Array) && m[0] == :raise_error then __check_raise(self, m[1], true) else Should.new(self, true) end
  end
end
def __check_raise(blk, args, neg)
  err = nil
  begin; blk.call; rescue Exception => e; err = e; end
  klass = args[0].is_a?(Class) ? args[0] : nil
  ok = err && (klass.nil? || err.is_a?(klass))
  raise RSpec::Failure, "expected #{neg ? 'no error' : (klass || 'an error')}, got #{err ? err.class : 'none'}" if (neg ? !err.nil? : !ok)
  true
end
def raise_error(*a) [:raise_error, a]; end
class ExpectProxy; def initialize(b) @b = b; end; def to(m) __check_raise(@b, m[1], false); end; def not_to(m) __check_raise(@b, m[1], true); end; alias to_not not_to; end
def expect(&b) ExpectProxy.new(b); end
def describe(name = nil, *_, &blk)
  g = RSpec::Group.new(name.to_s, RSpec.stack.last); RSpec.stack.push(g); blk.call; RSpec.stack.pop
end
alias context describe
def let(name, &blk) RSpec.stack.last.lets[name] = blk; end
def subject(&blk) let(:subject, &blk); end
def it(name = "", &blk) RSpec.tests << [RSpec.stack.last, name, blk]; end
ARGV.each { |f| load File.expand_path(f) }
pass = fail = 0; fails = []
RSpec.tests.each do |g, name, blk|
  ctx = Object.new; memo = {}
  g.all_lets.each { |k, v| ctx.define_singleton_method(k) { memo.key?(k) ? memo[k] : (memo[k] = instance_exec(&v)) } }
  begin; ctx.instance_exec(&blk); pass += 1
  rescue Exception => e; fail += 1; fails << "#{g.full} #{name}: #{e.class}: #{e.message[0, 150]}"; end
end
puts "#{pass} passed, #{fail} failed"; fails.each { |f| puts "  FAIL #{f}" }
